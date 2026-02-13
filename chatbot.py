"""
Main Chatbot Module
Orchestrates all components to provide multilingual database querying capabilities.
"""

import logging
from typing import Dict, Any
from language_handler import LanguageHandler
from router import QuestionRouter
from text_to_sql import TextToSQLConverter
from sql_executor import SQLExecutor
from answer_generator import AnswerGenerator
from chat_memory import ChatMemory
from schema_loader import SchemaLoader
from db_connection import DatabaseConnection

logger = logging.getLogger(__name__)


class MultilingualDBChatbot:
    """
    Main chatbot class that integrates all components.
    Handles multilingual queries and provides natural language answers from database.
    """
    
    def __init__(self, session_id: str = None):
        """Initialize the chatbot with all required components."""
        DatabaseConnection.initialize_pool()
        
        self.language_handler = LanguageHandler()
        self.schema_loader = SchemaLoader()
        self.router = QuestionRouter()
        self.text_to_sql = TextToSQLConverter(self.schema_loader)
        self.sql_executor = SQLExecutor()
        self.answer_generator = AnswerGenerator()
        self.chat_memory = ChatMemory()
        
        self.session_id = session_id or ChatMemory.generate_session_id()
        logger.info(f"Chatbot initialized with session ID: {self.session_id}")
    
    
    def process_query(self, user_query: str, user_id: str = "anonymous") -> Dict[str, Any]:
        """Process a user query end-to-end."""
        try:
            logger.info(f"Processing query: '{user_query}'")
            
            detected_lang = self.language_handler.detect_language(user_query)
            english_query = self.language_handler.translate_to_english(user_query, detected_lang)
            
            self.chat_memory.save_message(
                session_id=self.session_id,
                role="user",
                message=user_query,
                detected_language=detected_lang,
                user_id=user_id
            )
            
            # Use hybrid context (summary + recent messages)
            chat_context = self.chat_memory.get_hybrid_context(self.session_id, num_recent_messages=5)
            logger.info("Using hybrid context (summary + recent messages) for query processing")
            
            needs_db, routing_reason = self.router.needs_database_query(english_query)
            
            if not needs_db:
                answer, token_info = self.router.get_general_answer(english_query, chat_context)
                # Only translate back if the detected language is NOT English
                if detected_lang != 'en':
                    translated_answer = self.language_handler.translate_from_english(answer, detected_lang)
                else:
                    translated_answer = answer
                
                self.chat_memory.save_message(
                    session_id=self.session_id,
                    role="assistant",
                    message=translated_answer,
                    detected_language=detected_lang,
                    user_id=user_id
                )
                
                return {
                    "success": True,
                    "answer": translated_answer,
                    "original_question": user_query,
                    "detected_language": detected_lang,
                    "query_type": "general",
                    "session_id": self.session_id,
                    "token_usage": token_info
                }
            
            sql_query, sql_error = self.text_to_sql.generate_sql_with_retry(english_query)
            
            if sql_error:
                error_response = self.answer_generator.generate_error_response(english_query, sql_error)
                # Only translate back if the detected language is NOT English
                if detected_lang != 'en':
                    translated_error = self.language_handler.translate_from_english(error_response, detected_lang)
                else:
                    translated_error = error_response
                
                self.chat_memory.save_message(
                    session_id=self.session_id,
                    role="assistant",
                    message=translated_error,
                    detected_language=detected_lang,
                    user_id=user_id
                )
                
                return {
                    "success": False,
                    "answer": translated_error,
                    "error": sql_error,
                    "original_question": user_query,
                    "detected_language": detected_lang,
                    "query_type": "database",
                    "session_id": self.session_id
                }
            
            success, results = self.sql_executor.execute_sql(sql_query)
            
            if not success:
                error_response = self.answer_generator.generate_error_response(english_query, results)
                # Only translate back if the detected language is NOT English
                if detected_lang != 'en':
                    translated_error = self.language_handler.translate_from_english(error_response, detected_lang)
                else:
                    translated_error = error_response
                
                self.chat_memory.save_message(
                    session_id=self.session_id,
                    role="assistant",
                    message=translated_error,
                    detected_language=detected_lang,
                    sql_query=sql_query,
                    user_id=user_id
                )
                
                return {
                    "success": False,
                    "answer": translated_error,
                    "error": results,
                    "sql_query": sql_query,
                    "original_question": user_query,
                    "detected_language": detected_lang,
                    "query_type": "database",
                    "session_id": self.session_id
                }
            
            answer, token_info = self.answer_generator.generate_answer(
                question=english_query,
                sql_query=sql_query,
                query_results=results,
                chat_history=chat_context
            )
            
            # Only translate back if the detected language is NOT English
            if detected_lang != 'en':
                translated_answer = self.language_handler.translate_from_english(answer, detected_lang)
            else:
                translated_answer = answer
            
            self.chat_memory.save_message(
                session_id=self.session_id,
                role="assistant",
                message=translated_answer,
                detected_language=detected_lang,
                sql_query=sql_query,
                user_id=user_id
            )
            
            return {
                "success": True,
                "answer": translated_answer,
                "sql_query": sql_query,
                "num_results": len(results),
                "original_question": user_query,
                "detected_language": detected_lang,
                "query_type": "database",
                "session_id": self.session_id,
                "token_usage": token_info
            }
            
        except Exception as e:
            logger.error(f"Error processing query: {e}", exc_info=True)
            error_msg = f"I apologize, but I encountered an unexpected error: {str(e)}"
            # Only translate back if the detected language is NOT English
            if detected_lang != 'en':
                translated_error = self.language_handler.translate_from_english(error_msg, detected_lang)
            else:
                translated_error = error_msg
            
            return {
                "success": False,
                "answer": translated_error,
                "error": str(e),
                "original_question": user_query,
                "detected_language": detected_lang,
                "session_id": self.session_id
            }
    
    def get_chat_history(self, limit: int = 20) -> list:
        """Get chat history for current session."""
        return self.chat_memory.get_session_history(self.session_id, limit)
    
    def clear_history(self) -> bool:
        """Clear chat history for current session."""
        return self.chat_memory.clear_session_history(self.session_id)
    
    def refresh_schema(self):
        """Refresh database schema cache."""
        self.schema_loader.refresh_schema()
