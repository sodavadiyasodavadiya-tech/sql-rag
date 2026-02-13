"""
Chat Memory Module
Manages conversation history storage and retrieval in MySQL database.
"""

import logging
from datetime import datetime
from typing import List, Dict, Optional, Any
from db_connection import execute_query
import uuid

logger = logging.getLogger(__name__)


class ChatMemory:
    """
    Manages chat conversation history in MySQL database.
    Stores messages with session context and language information.
    Now includes automatic session summarization.
    """
    
    def __init__(self):
        self._ensure_table_exists()
        
        # Initialize summary manager
        try:
            from session_summary import SessionSummaryManager
            self.summary_manager = SessionSummaryManager()
            logger.info("ChatMemory initialized with SessionSummaryManager")
        except Exception as e:
            logger.warning(f"Could not initialize SessionSummaryManager: {e}")
            self.summary_manager = None
    
    def _ensure_table_exists(self):
        """
        Create chat_history table if it doesn't exist.
        """
        try:
            create_table_query = """
            CREATE TABLE IF NOT EXISTS chat_history (
                id INT AUTO_INCREMENT PRIMARY KEY,
                session_id VARCHAR(255) NOT NULL,
                user_id VARCHAR(255) DEFAULT 'anonymous',
                role ENUM('user', 'assistant') NOT NULL,
                message TEXT NOT NULL,
                detected_language VARCHAR(10),
                sql_query TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_session_id (session_id),
                INDEX idx_timestamp (timestamp)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """
            
            execute_query(create_table_query, fetch=False)
            logger.info("Chat history table ensured to exist")
            
        except Exception as e:
            logger.error(f"Error creating chat_history table: {e}")
            raise
    
    def save_message(
        self,
        session_id: str,
        role: str,
        message: str,
        detected_language: str = None,
        sql_query: str = None,
        user_id: str = "anonymous"
    ) -> int:
        """
        Save a chat message to the database.
        Automatically triggers summary update.
        
        Args:
            session_id: Unique session identifier
            role: 'user' or 'assistant'
            message: Message content
            detected_language: Detected language code
            sql_query: SQL query if applicable
            user_id: User identifier
            
        Returns:
            Message ID
        """
        try:
            query = """
            INSERT INTO chat_history 
            (session_id, user_id, role, message, detected_language, sql_query, timestamp)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            
            params = (
                session_id,
                user_id,
                role,
                message,
                detected_language,
                sql_query,
                datetime.now()
            )
            
            message_id = execute_query(query, params, fetch=False)
            logger.info(f"Saved message to chat history: session={session_id}, role={role}")
            
            # Trigger summary update asynchronously
            if self.summary_manager:
                try:
                    self.summary_manager.update_summary(session_id, message, role)
                except Exception as e:
                    logger.warning(f"Failed to update summary: {e}")
            
            return message_id
            
        except Exception as e:
            logger.error(f"Error saving message to chat history: {e}")
            raise
    
    def get_session_history(
        self,
        session_id: str,
        limit: int = 10
    ) -> List[Dict]:
        """
        Retrieve chat history for a session.
        
        Args:
            session_id: Session identifier
            limit: Maximum number of messages to retrieve
            
        Returns:
            List of message dictionaries
        """
        try:
            query = """
            SELECT id, session_id, user_id, role, message, 
                   detected_language, sql_query, timestamp
            FROM chat_history
            WHERE session_id = %s
            ORDER BY timestamp DESC
            LIMIT %s
            """
            
            results = execute_query(query, (session_id, limit))
            
            # Reverse to get chronological order
            messages = list(reversed(results))
            
            logger.info(f"Retrieved {len(messages)} messages for session {session_id}")
            
            return messages
            
        except Exception as e:
            logger.error(f"Error retrieving session history: {e}")
            return []
    
    def get_recent_context(
        self,
        session_id: str,
        num_messages: int = 10
    ) -> List[Dict]:
        """
        Get recent conversation context for LLM.
        
        Args:
            session_id: Session identifier
            num_messages: Number of recent messages to retrieve
            
        Returns:
            List of messages formatted for LLM context
        """
        messages = self.get_session_history(session_id, limit=num_messages)
        
        # Format for LLM
        context = []
        for msg in messages:
            context.append({
                "role": msg["role"],
                "message": msg["message"]
            })
        
        return context
    
    def get_summary_context(self, session_id: str) -> Optional[str]:
        """
        Get conversation context as a summary instead of raw messages.
        More efficient for long conversations.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Summary text or None if no summary exists
        """
        if not self.summary_manager:
            logger.warning("Summary manager not available, falling back to recent context")
            return None
        
        try:
            summary = self.summary_manager.get_summary(session_id)
            
            if summary:
                logger.info(f"Retrieved summary context for session {session_id}")
                return summary
            else:
                logger.info(f"No summary found for session {session_id}")
                return None
                
        except Exception as e:
            logger.error(f"Error retrieving summary context: {e}")
            return None
    
    def get_hybrid_context(
        self,
        session_id: str,
        num_recent_messages: int = 5
    ) -> Dict[str, Any]:
        """
        Get hybrid context combining summary and recent messages.
        This provides both long-term memory (summary) and immediate context (recent messages).
        
        Args:
            session_id: Session identifier
            num_recent_messages: Number of recent messages to include (default: 5)
            
        Returns:
            Dictionary with 'summary' and 'recent_messages' keys
        """
        hybrid_context = {
            "summary": None,
            "recent_messages": []
        }
        
        try:
            # Get summary for long-term context
            if self.summary_manager:
                summary = self.summary_manager.get_summary(session_id)
                if summary:
                    hybrid_context["summary"] = summary
                    logger.info(f"Retrieved summary for hybrid context: session {session_id}")
            
            # Get recent messages for immediate context
            recent_messages = self.get_recent_context(session_id, num_messages=num_recent_messages)
            if recent_messages:
                hybrid_context["recent_messages"] = recent_messages
                logger.info(f"Retrieved {len(recent_messages)} recent messages for hybrid context")
            
            return hybrid_context
            
        except Exception as e:
            logger.error(f"Error retrieving hybrid context: {e}")
            # Fallback to just recent messages
            return {
                "summary": None,
                "recent_messages": self.get_recent_context(session_id, num_messages=num_recent_messages)
            }
    
    def clear_session_history(self, session_id: str) -> bool:
        """
        Clear all messages and summary for a session.
        
        Args:
            session_id: Session identifier
            
        Returns:
            True if successful
        """
        try:
            query = "DELETE FROM chat_history WHERE session_id = %s"
            execute_query(query, (session_id,), fetch=False)
            
            # Also clear the summary
            if self.summary_manager:
                self.summary_manager.clear_summary(session_id)
            
            logger.info(f"Cleared chat history and summary for session {session_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error clearing session history: {e}")
            return False
    
    def get_all_sessions(self, user_id: str = None) -> List[str]:
        """
        Get list of all session IDs.
        
        Args:
            user_id: Optional user ID filter
            
        Returns:
            List of session IDs
        """
        try:
            if user_id:
                query = """
                SELECT DISTINCT session_id 
                FROM chat_history 
                WHERE user_id = %s
                ORDER BY MAX(timestamp) DESC
                """
                results = execute_query(query, (user_id,))
            else:
                query = """
                SELECT DISTINCT session_id 
                FROM chat_history 
                ORDER BY MAX(timestamp) DESC
                """
                results = execute_query(query)
            
            sessions = [row['session_id'] for row in results]
            return sessions
            
        except Exception as e:
            logger.error(f"Error retrieving sessions: {e}")
            return []
    
    @staticmethod
    def generate_session_id() -> str:
        """
        Generate a unique session ID.
        
        Returns:
            UUID-based session ID
        """
        return str(uuid.uuid4())
