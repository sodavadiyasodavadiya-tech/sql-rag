"""
SQL Executor Module
Safely executes validated SQL queries against the MySQL database.
"""

import logging
from typing import List, Dict, Any
from db_connection import execute_query
from sql_validator import SQLValidator

logger = logging.getLogger(__name__)


class SQLExecutor:
    """
    Executes validated SQL queries and returns results in a structured format.
    """
    
    def __init__(self):
        self.validator = SQLValidator()
    
    def execute_sql(self, sql: str) -> tuple[bool, Any]:
        """
        Execute a SQL query after validation.
        
        Args:
            sql: SQL query to execute
            
        Returns:
            Tuple of (success: bool, results/error_message)
        """
        try:
            # Validate SQL before execution
            is_valid, error_msg = self.validator.validate_sql(sql)
            
            if not is_valid:
                logger.warning(f"SQL validation failed: {error_msg}")
                return False, error_msg
            
            # Execute the query
            logger.info(f"Executing SQL: {sql}")
            results = execute_query(sql, fetch=True)
            
            logger.info(f"Query executed successfully. Rows returned: {len(results)}")
            
            return True, results
            
        except Exception as e:
            error_message = f"Error executing SQL query: {str(e)}"
            logger.error(error_message)
            return False, error_message
    
    def format_results(self, results: List[Dict]) -> str:
        """
        Format query results as human-readable text.
        
        Args:
            results: Query results from database
            
        Returns:
            Formatted results as string
        """
        if not results:
            return "No data found."
        
        # If single row with single column, return the value
        if len(results) == 1 and len(results[0]) == 1:
            value = list(results[0].values())[0]
            return str(value)
        
        # Format as table-like structure
        formatted = ""
        
        # Get column names
        columns = list(results[0].keys())
        
        # Add header
        formatted += " | ".join(columns) + "\n"
        formatted += "-" * (len(formatted) - 1) + "\n"
        
        # Add rows
        for row in results[:50]:  # Limit to 50 rows for readability
            values = [str(row.get(col, '')) for col in columns]
            formatted += " | ".join(values) + "\n"
        
        if len(results) > 50:
            formatted += f"\n... and {len(results) - 50} more rows"
        
        return formatted
    
    def get_result_summary(self, results: List[Dict]) -> str:
        """
        Get a summary of query results.
        
        Args:
            results: Query results
            
        Returns:
            Summary string
        """
        if not results:
            return "Query returned no results."
        
        num_rows = len(results)
        num_cols = len(results[0].keys()) if results else 0
        
        return f"Query returned {num_rows} row(s) with {num_cols} column(s)."
