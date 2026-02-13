"""
Text-to-SQL Converter Module
Converts natural language questions to SQL queries using LLM with schema awareness.
"""

import logging
from groq import Groq
from config import GROQ_API_KEY, LLM_MODEL, LLM_TEMPERATURE
from schema_loader import SchemaLoader

logger = logging.getLogger(__name__)


class TextToSQLConverter:
    """
    Converts natural language questions to SQL queries.
    Uses schema-aware prompting for accurate SQL generation.
    """
    
    def __init__(self, schema_loader: SchemaLoader):
        self.client = Groq(api_key=GROQ_API_KEY)
        self.schema_loader = schema_loader
    
    def generate_sql(self, question: str, retry_with_error: str = None) -> str:
        """
        Generate SQL query from natural language question.
        
        Args:
            question: User's question in English
            retry_with_error: Previous error message for retry attempts
            
        Returns:
            Generated SQL query
        """
        try:
            # Get database schema
            schema_text = self.schema_loader.get_schema_as_text()
            
            # Build prompt
            system_prompt = """You are an expert SQL query generator. Your task is to convert natural language questions into valid MySQL SELECT queries.

CRITICAL RULES:
1. Generate ONLY SELECT queries (read-only operations)
2. DO NOT use: DELETE, DROP, UPDATE, INSERT, ALTER, CREATE, TRUNCATE, or any data modification commands
3. DO NOT include semicolons at the end of queries
4. Use proper JOIN syntax when querying multiple tables
5. Use appropriate WHERE clauses for filtering
6. Use aggregate functions (COUNT, SUM, AVG, etc.) when needed
7. Return ONLY the SQL query, no explanations or markdown formatting
8. Ensure the query is syntactically correct for MySQL
9. Pay attention to "Possible values" for columns in the schema and use EXACT values in WHERE clauses

IMPORTANT - ALWAYS INCLUDE PRICING DETAILS:
10. When querying footwear/product tables, ALWAYS include these columns in SELECT:
    - product_name (or equivalent name column)
    - brand
    - price (CRITICAL - always include)
    - rating (if available)
    - color
    - size
    - category or sub_category
11. For product searches/recommendations, use: SELECT product_name, brand, price, rating, color, size, sub_category FROM footwear WHERE ...
12. For price-related queries (cheapest, expensive, under X), ORDER BY price ASC/DESC
13. For "best" or "top rated", ORDER BY rating DESC
14. Use LIKE '%value%' for text searches to handle partial matches

EXAMPLES:
- "show me Nike shoes" → SELECT product_name, brand, price, rating, color, size, sub_category FROM footwear WHERE brand LIKE '%Nike%' LIMIT 10
- "cheapest running shoes" → SELECT product_name, brand, price, rating, color, size FROM footwear WHERE sub_category LIKE '%Running%' ORDER BY price ASC LIMIT 5
- "best rated shoes under 2000" → SELECT product_name, brand, price, rating, color, size FROM footwear WHERE price < 2000 ORDER BY rating DESC LIMIT 10

If the question cannot be answered with the available schema, return: "CANNOT_GENERATE_SQL"
"""
            
            user_prompt = f"""{schema_text}

User Question: "{question}"
"""
            
            # Add error feedback for retry
            if retry_with_error:
                user_prompt += f"\n\nPrevious attempt failed with error: {retry_with_error}\nPlease generate a corrected SQL query."
            
            user_prompt += "\n\nGenerate the SQL query:"
            
            response = self.client.chat.completions.create(
                model=LLM_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=LLM_TEMPERATURE,
                max_tokens=500
            )
            
            sql_query = response.choices[0].message.content.strip()
            
            # Clean up the query
            sql_query = self._clean_sql_query(sql_query)
            
            logger.info(f"Generated SQL for question '{question}': {sql_query}")
            
            return sql_query
            
        except Exception as e:
            logger.error(f"Error generating SQL: {e}")
            raise
    
    def _clean_sql_query(self, sql: str) -> str:
        """
        Clean and normalize SQL query.
        
        Args:
            sql: Raw SQL query
            
        Returns:
            Cleaned SQL query
        """
        # Remove markdown code blocks if present
        if sql.startswith("```"):
            lines = sql.split("\n")
            sql = "\n".join(lines[1:-1]) if len(lines) > 2 else sql
        
        # Remove 'sql' language identifier
        sql = sql.replace("```sql", "").replace("```", "")
        
        # Remove trailing semicolons
        sql = sql.rstrip(";").strip()
        
        # Remove extra whitespace
        sql = " ".join(sql.split())
        
        return sql
    
    def generate_sql_with_retry(self, question: str, max_retries: int = 2) -> tuple[str, str]:
        """
        Generate SQL with automatic retry on validation errors.
        
        Args:
            question: User's question
            max_retries: Maximum number of retry attempts
            
        Returns:
            Tuple of (sql_query, error_message)
        """
        from sql_validator import SQLValidator
        
        validator = SQLValidator()
        last_error = None
        
        for attempt in range(max_retries + 1):
            try:
                # Generate SQL
                sql = self.generate_sql(question, retry_with_error=last_error)
                
                # Validate SQL
                is_valid, error_msg = validator.validate_sql(sql)
                
                if is_valid:
                    return sql, None
                else:
                    last_error = error_msg
                    logger.warning(f"SQL validation failed (attempt {attempt + 1}): {error_msg}")
                    
                    if attempt == max_retries:
                        return None, error_msg
                        
            except Exception as e:
                last_error = str(e)
                logger.error(f"Error in SQL generation attempt {attempt + 1}: {e}")
                
                if attempt == max_retries:
                    return None, last_error
        
        return None, "Failed to generate valid SQL after maximum retries"
