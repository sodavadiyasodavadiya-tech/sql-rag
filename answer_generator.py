"""
Answer Generator Module
Generates natural language answers from SQL query results using LLM.
"""

import logging
from groq import Groq
import google.generativeai as genai
from config import GROQ_API_KEY, GEMINI_API_KEY, GEMINI_MODEL, GROQ_MODEL
from typing import List, Dict

logger = logging.getLogger(__name__)


class AnswerGenerator:
    """
    Generates human-friendly natural language answers from SQL query results.
    Provides context-aware responses with reasoning.
    """
    
    def __init__(self):
        # Initialize Groq client (fallback)
        self.groq_client = Groq(api_key=GROQ_API_KEY)
        
        # Initialize Gemini client (primary)
        if GEMINI_API_KEY and GEMINI_API_KEY != "your_gemini_api_key_here":
            genai.configure(api_key=GEMINI_API_KEY)
            self.gemini_available = True
            logger.info("Gemini 2.5 Flash initialized as primary model")
        else:
            self.gemini_available = False
            logger.warning("Gemini API key not configured, using Groq only")
    
    def generate_answer(
        self, 
        question: str, 
        sql_query: str, 
        query_results: List[Dict],
        chat_history: List[Dict] = None
    ) -> tuple:
        """
        Generate a natural language answer from query results.
        Uses Gemini 2.5 Flash as primary, Groq Llama as fallback.
        
        Args:
            question: Original user question
            sql_query: SQL query that was executed
            query_results: Results from the database
            chat_history: Previous conversation context
            
        Returns:
            Tuple of (answer, token_info) where token_info contains input_tokens, output_tokens, total_tokens, model
        """
        try:
            # Format results for LLM
            results_text = self._format_results_for_llm(query_results)
            
            # Build system prompt with structured formatting instructions
            system_prompt = """You are a helpful data analyst assistant. Your task is to:
1. Analyze the SQL query results
2. Provide a clear, well-structured natural language answer
3. Include relevant insights and context
4. If no data was found, explain that politely
5. Do NOT show the SQL query in your response unless specifically asked
6. Be conversational and helpful

IMPORTANT FORMATTING RULES:
- Use clear sections with headers when appropriate
- Use bullet points (•) for lists of items
- Use numbered lists (1., 2., 3.) for sequential information
- Highlight key information like prices, counts, or important details
- Group similar items together
- **ALWAYS show pricing information prominently when available**
- For product recommendations, format each item clearly with:
  • **Product name and brand** (as header)
  • **💰 Price: ₹X,XXX** (ALWAYS show price first if available)
  • **⭐ Rating: X.X/5** (if available)
  • Key features (size, color, category)
- Keep the response concise but informative
- Use line breaks to separate different sections

PRICING DISPLAY RULES:
- ALWAYS include price when it's in the data
- Format prices with rupee symbol: ₹1,234.56
- For price comparisons, show the range: "₹1,000 - ₹5,000"
- Highlight "best value" or "budget-friendly" options when relevant

EXAMPLE GOOD FORMAT:
"I found 15 running shoes in our collection. Here are some top recommendations:

**🏆 Top Rated Options:**

• **Nike Running Shoes - Grey (Size 6)**
  💰 Price: ₹1,213 | ⭐ Rating: 4.7/5
  Category: Running Shoes | Color: Grey
  
• **Adidas Running Shoes - Blue (Size 8)**
  💰 Price: ₹3,531 | ⭐ Rating: 4.5/5
  Category: Running Shoes | Color: Blue

**💵 Budget-Friendly Options:**

• **Campus Running Shoes - White (Size 8)**
  💰 Price: ₹1,008 | ⭐ Rating: 4.2/5
  Category: Running Shoes | Color: White

All shoes feature breathable materials and are designed for comfort during long runs."

Format your response in a clear, easy-to-read manner with proper structure and ALWAYS include pricing details."""
            
            # Build user prompt with context
            user_prompt = f"""User Question: "{question}"

SQL Query Executed: {sql_query}

Query Results:
{results_text}

Please provide a natural language answer to the user's question based on these results. Be clear, concise, and helpful."""
            
            # Try Gemini first (primary model)
            if self.gemini_available:
                try:
                    answer, token_info = self._generate_with_gemini(system_prompt, user_prompt, chat_history)
                    logger.info(f"Generated answer using Gemini for question: '{question}'")
                    logger.info(f"Token usage - Input: {token_info['input_tokens']}, Output: {token_info['output_tokens']}, Total: {token_info['total_tokens']}")
                    return answer, token_info
                except Exception as gemini_error:
                    logger.warning(f"Gemini failed: {gemini_error}. Falling back to Groq...")
            
            # Fallback to Groq
            answer, token_info = self._generate_with_groq(system_prompt, user_prompt, chat_history)
            logger.info(f"Generated answer using Groq (fallback) for question: '{question}'")
            logger.info(f"Token usage - Input: {token_info['input_tokens']}, Output: {token_info['output_tokens']}, Total: {token_info['total_tokens']}")
            return answer, token_info
            
        except Exception as e:
            logger.error(f"Error generating answer: {e}")
            return f"I found the data, but encountered an error while formulating the answer: {str(e)}", {
                "input_tokens": 0,
                "output_tokens": 0,
                "total_tokens": 0,
                "model": "error"
            }
    
    def _generate_with_gemini(self, system_prompt: str, user_prompt: str, chat_history = None) -> tuple:
        """Generate answer using Gemini 2.5 Flash with token tracking"""
        # Combine system and user prompts for Gemini
        full_prompt = f"{system_prompt}\n\n{user_prompt}"
        
        # Add chat history context if available
        if chat_history:
            # Check if it's a hybrid context (dict with summary and recent_messages)
            if isinstance(chat_history, dict):
                history_text = ""
                
                # Add summary for long-term context
                if chat_history.get("summary"):
                    history_text += f"\n\n**Background Context (Conversation Summary):**\n{chat_history['summary']}\n"
                
                # Add recent messages for immediate context
                if chat_history.get("recent_messages"):
                    history_text += "\n**Recent Discussion (Last Few Messages):**\n"
                    for msg in chat_history["recent_messages"][-5:]:  # Last 5 messages
                        role = msg.get("role", "user")
                        message = msg.get("message", "")
                        history_text += f"{role}: {message}\n"
                
                if history_text:
                    full_prompt = history_text + "\n" + full_prompt
            
            # Legacy support: Check if it's a summary string
            elif isinstance(chat_history, str):
                history_text = f"\n\nConversation Summary:\n{chat_history}\n"
                full_prompt = history_text + "\n" + full_prompt
            
            # Legacy support: Check if it's a list of messages
            elif isinstance(chat_history, list):
                history_text = "\n\nPrevious conversation context:\n"
                for msg in chat_history[-5:]:  # Last 5 messages
                    role = msg.get("role", "user")
                    message = msg.get("message", "")
                    history_text += f"{role}: {message}\n"
                full_prompt = history_text + "\n" + full_prompt
        
        # Generate with Gemini
        model = genai.GenerativeModel(GEMINI_MODEL)
        response = model.generate_content(full_prompt)
        
        # Extract token usage from response
        token_info = {
            "input_tokens": response.usage_metadata.prompt_token_count if hasattr(response, 'usage_metadata') else 0,
            "output_tokens": response.usage_metadata.candidates_token_count if hasattr(response, 'usage_metadata') else 0,
            "total_tokens": response.usage_metadata.total_token_count if hasattr(response, 'usage_metadata') else 0,
            "model": GEMINI_MODEL
        }
        
        return response.text.strip(), token_info
    
    def _generate_with_groq(self, system_prompt: str, user_prompt: str, chat_history = None) -> tuple:
        """Generate answer using Groq Llama (fallback) with token tracking"""
        # Build messages array
        messages = [{"role": "system", "content": system_prompt}]
        
        # Add chat history if available
        if chat_history:
            # Check if it's a hybrid context (dict with summary and recent_messages)
            if isinstance(chat_history, dict):
                # Add summary as system context
                if chat_history.get("summary"):
                    messages.append({
                        "role": "system", 
                        "content": f"Background Context (Conversation Summary): {chat_history['summary']}"
                    })
                
                # Add recent messages for immediate context
                if chat_history.get("recent_messages"):
                    for msg in chat_history["recent_messages"][-5:]:  # Last 5 messages
                        role = msg.get("role", "user")
                        message = msg.get("message", "")
                        messages.append({"role": role, "content": message})
            
            # Legacy support: Check if it's a summary string
            elif isinstance(chat_history, str):
                messages.append({"role": "system", "content": f"Conversation Summary: {chat_history}"})
            
            # Legacy support: Check if it's a list of messages
            elif isinstance(chat_history, list):
                for msg in chat_history[-5:]:  # Last 5 messages
                    role = msg.get("role", "user")
                    message = msg.get("message", "")
                    messages.append({"role": role, "content": message})
        
        # Add current query
        messages.append({"role": "user", "content": user_prompt})
        
        response = self.groq_client.chat.completions.create(
            model=GROQ_MODEL,
            messages=messages,
            temperature=0.7,
            max_tokens=800
        )
        
        # Extract token usage from response
        token_info = {
            "input_tokens": response.usage.prompt_tokens if hasattr(response, 'usage') else 0,
            "output_tokens": response.usage.completion_tokens if hasattr(response, 'usage') else 0,
            "total_tokens": response.usage.total_tokens if hasattr(response, 'usage') else 0,
            "model": GROQ_MODEL
        }
        
        return response.choices[0].message.content.strip(), token_info
    
    def _format_results_for_llm(self, results: List[Dict]) -> str:
        """
        Format query results for LLM consumption in a structured way.
        
        Args:
            results: Query results
            
        Returns:
            Formatted results string
        """
        if not results:
            return "No data found in the database for this query."
        
        # Limit results to avoid token limits
        max_rows = 20  # Increased from 10 to show more options
        limited_results = results[:max_rows]
        
        formatted = f"**Total Results Found:** {len(results)} items\n\n"
        
        if len(results) == 1 and len(results[0]) == 1:
            # Single value result
            value = list(results[0].values())[0]
            formatted += f"**Result:** {value}"
        else:
            # Multiple rows/columns - use structured table format
            formatted += "**Data Sample:**\n\n"
            
            # Get column names
            columns = list(limited_results[0].keys())
            
            # Prioritize certain columns for better display
            priority_keywords = ['product_name', 'name', 'title', 'brand', 'price', 'rating', 
                                'category', 'sub_category', 'color', 'size', 'gender', 'id']
            
            # Reorder columns by priority
            priority_cols = [col for col in columns if col.lower() in [k.lower() for k in priority_keywords]]
            other_cols = [col for col in columns if col not in priority_cols]
            ordered_columns = priority_cols + other_cols
            
            # Limit columns if too many (show max 8 most relevant)
            if len(ordered_columns) > 8:
                ordered_columns = ordered_columns[:8]
                formatted += f"*(Showing {len(ordered_columns)} of {len(columns)} columns)*\n\n"
            
            # Format each row in a structured way
            for i, row in enumerate(limited_results, 1):
                formatted += f"**Item {i}:**\n"
                for col in ordered_columns:
                    if col in row and row[col] is not None:
                        # Format column name nicely
                        col_display = col.replace('_', ' ').title()
                        value = row[col]
                        
                        # Format specific types
                        if 'price' in col.lower() and isinstance(value, (int, float)):
                            formatted += f"  • {col_display}: ₹{value:,.2f}\n"
                        elif 'rating' in col.lower() and isinstance(value, (int, float)):
                            formatted += f"  • {col_display}: {value}/5.0\n"
                        else:
                            formatted += f"  • {col_display}: {value}\n"
                formatted += "\n"
            
            if len(results) > max_rows:
                formatted += f"*...and {len(results) - max_rows} more items*\n"
        
        return formatted
    
    def generate_error_response(self, question: str, error_message: str) -> str:
        """
        Generate a user-friendly error response.
        Uses Gemini 2.5 Flash as primary, Groq Llama as fallback.
        
        Args:
            question: User's question
            error_message: Technical error message
            
        Returns:
            User-friendly error response
        """
        try:
            system_prompt = "You are a helpful assistant. Provide friendly error messages."
            
            user_prompt = f"""The user asked: "{question}"

However, there was an error: {error_message}

Please provide a polite, user-friendly response explaining that you couldn't answer the question and why. Don't include technical details unless necessary. Suggest what the user might try instead if applicable."""
            
            # Try Gemini first
            if self.gemini_available:
                try:
                    full_prompt = f"{system_prompt}\n\n{user_prompt}"
                    model = genai.GenerativeModel(GEMINI_MODEL)
                    response = model.generate_content(full_prompt)
                    return response.text.strip()
                except Exception as gemini_error:
                    logger.warning(f"Gemini failed for error response: {gemini_error}. Using Groq...")
            
            # Fallback to Groq
            response = self.groq_client.chat.completions.create(
                model=GROQ_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                max_tokens=300
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            logger.error(f"Error generating error response: {e}")
            return f"I apologize, but I couldn't process your question due to an error: {error_message}"
