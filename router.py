"""
Question Router Module
Determines whether a user question requires database querying or can be answered directly.
"""

import logging
from groq import Groq
from config import GROQ_API_KEY, LLM_MODEL

logger = logging.getLogger(__name__)


class QuestionRouter:
    """
    Routes user questions to appropriate handlers:
    - Database queries for data-related questions
    - Direct LLM responses for general questions
    """
    
    def __init__(self):
        self.client = Groq(api_key=GROQ_API_KEY)
    
    def needs_database_query(self, question: str) -> tuple[bool, str]:
        """
        Determine if a question requires database querying.
        
        Args:
            question: User's question in English
            
        Returns:
            Tuple of (needs_db: bool, reasoning: str)
        """
        try:
            prompt = f"""You are a question classifier for a footwear/product database chatbot. 
The database contains information about shoes, footwear products, brands, prices, colors, sizes, etc.

Determine if the following question requires querying the database or can be answered with general knowledge.

Question: "{question}"

Classification Rules:
- Choose "DATABASE" if the question:
  * Asks about products, shoes, footwear, items in the database
  * Requests recommendations, suggestions, or searches for products
  * Asks about prices, brands, colors, sizes, availability
  * Wants to see/show/find/list specific products or data
  * Asks "what do you have", "show me", "find", "suggest", "recommend"
  * Asks about counts, statistics, or data from the database
  * Mentions "from database", "in database", "your database"

- Choose "GENERAL" if the question:
  * Asks about concepts, definitions, or general knowledge
  * Asks "what is", "how to", "explain" (general topics, not about products)
  * Is a greeting or casual conversation
  * Asks about the chatbot itself (not the data)

Examples:
- "suggest me white shoes" → DATABASE
- "show me Nike products" → DATABASE  
- "what shoes do you have" → DATABASE
- "find red shoes under 2000" → DATABASE
- "what is SQL?" → GENERAL
- "hello" → GENERAL

Respond with ONLY one word: either "DATABASE" or "GENERAL"
"""
            
            response = self.client.chat.completions.create(
                model=LLM_MODEL,
                messages=[
                    {"role": "system", "content": "You are a question classifier for a footwear database. Respond with only DATABASE or GENERAL."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=10
            )
            
            classification = response.choices[0].message.content.strip().upper()
            
            needs_db = classification == "DATABASE"
            reasoning = f"Question classified as: {classification}"
            
            logger.info(f"Question routing: '{question}' -> {classification}")
            
            return needs_db, reasoning
            
        except Exception as e:
            logger.error(f"Error in question routing: {e}")
            # Default to database query on error to be safe
            return True, f"Error in classification, defaulting to database query: {str(e)}"
    
    def get_general_answer(self, question: str, chat_history: list = None) -> tuple:
        """
        Get a direct answer from LLM for general questions.
        
        Args:
            question: User's question
            chat_history: Previous conversation context
            
        Returns:
            Tuple of (answer: str, token_info: dict)
        """
        try:
            # Build messages array
            messages = [
                {"role": "system", "content": "You are a helpful assistant. Provide clear, concise, and accurate answers to user questions."}
            ]
            
            # Add chat history
            # Add chat history
            if chat_history:
                # Handle hybrid context (dictionary)
                if isinstance(chat_history, dict):
                    # Add summary if available
                    if chat_history.get("summary"):
                        messages.append({
                            "role": "system", 
                            "content": f"Previous conversation summary: {chat_history['summary']}"
                        })
                    
                    # Add recent messages
                    if chat_history.get("recent_messages"):
                        for msg in chat_history["recent_messages"][-5:]:
                            role = msg.get("role", "user")
                            message = msg.get("message", "")
                            messages.append({"role": role, "content": message})
                
                # Handle legacy list format
                elif isinstance(chat_history, list):
                    for msg in chat_history[-5:]:  # Last 5 messages for context
                        role = msg.get("role", "user")
                        message = msg.get("message", "")
                        messages.append({"role": role, "content": message})
            
            # Add current question
            messages.append({"role": "user", "content": question})
            
            response = self.client.chat.completions.create(
                model=LLM_MODEL,
                messages=messages,
                temperature=0.7,
                max_tokens=500
            )
            
            answer = response.choices[0].message.content.strip()
            
            # Extract token info
            token_info = {
                "input_tokens": response.usage.prompt_tokens if hasattr(response, 'usage') else 0,
                "output_tokens": response.usage.completion_tokens if hasattr(response, 'usage') else 0,
                "total_tokens": response.usage.total_tokens if hasattr(response, 'usage') else 0,
                "model": LLM_MODEL
            }
            
            logger.info(f"Generated general answer for: '{question}'")
            
            return answer, token_info
            
        except Exception as e:
            logger.error(f"Error generating general answer: {e}")
            return f"I apologize, but I encountered an error while processing your question: {str(e)}", {}
            