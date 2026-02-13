"""
Session Summary Manager Module
Manages continuous summarization of chat sessions using LLM.
"""

import logging
from typing import Optional, Dict
from datetime import datetime
from db_connection import execute_query
from groq import Groq
from config import GROQ_API_KEY, GROQ_MODEL

logger = logging.getLogger(__name__)


class SessionSummaryManager:
    """
    Manages session summaries using continuous summarization approach.
    Updates summaries incrementally as new messages arrive.
    """
    
    def __init__(self):
        """Initialize the summary manager with Groq."""
        if GROQ_API_KEY:
            self.groq_client = Groq(api_key=GROQ_API_KEY)
            self.groq_available = True
            logger.info(f"SessionSummaryManager initialized with Groq ({GROQ_MODEL})")
        else:
            self.groq_available = False
            logger.warning("Groq API key not configured for summarization")
        
        self._ensure_table_exists()
    
    def _ensure_table_exists(self):
        """Create session_summaries table if it doesn't exist."""
        try:
            create_table_query = """
            CREATE TABLE IF NOT EXISTS session_summaries (
                id INT AUTO_INCREMENT PRIMARY KEY,
                session_id VARCHAR(255) NOT NULL UNIQUE,
                summary TEXT NOT NULL,
                message_count INT DEFAULT 0,
                last_updated DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_session_id (session_id),
                INDEX idx_last_updated (last_updated)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """
            
            execute_query(create_table_query, fetch=False)
            logger.info("Session summaries table ensured to exist")
            
        except Exception as e:
            logger.error(f"Error creating session_summaries table: {e}")
            raise
    
    def get_summary(self, session_id: str) -> Optional[str]:
        """
        Retrieve the current summary for a session.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Summary text or None if no summary exists
        """
        try:
            query = """
            SELECT summary, message_count, last_updated
            FROM session_summaries
            WHERE session_id = %s
            """
            
            results = execute_query(query, (session_id,))
            
            if results and len(results) > 0:
                logger.info(f"Retrieved summary for session {session_id}: {results[0]['message_count']} messages")
                return results[0]['summary']
            
            return None
            
        except Exception as e:
            logger.error(f"Error retrieving summary: {e}")
            return None
    
    def update_summary(
        self,
        session_id: str,
        new_message: str,
        role: str
    ) -> bool:
        """
        Update the session summary with a new message.
        Uses incremental summarization for efficiency.
        
        Args:
            session_id: Session identifier
            new_message: New message content
            role: 'user' or 'assistant'
            
        Returns:
            True if successful
        """
        if not self.groq_available:
            logger.warning("Groq not available, skipping summary update")
            return False
        
        try:
            # Get existing summary
            existing_summary = self.get_summary(session_id)
            
            # Generate new summary
            new_summary = self._generate_updated_summary(
                existing_summary,
                new_message,
                role
            )
            
            if not new_summary:
                logger.error("Failed to generate summary")
                return False
            
            # Save or update summary
            if existing_summary:
                # Update existing summary
                query = """
                UPDATE session_summaries
                SET summary = %s,
                message_count = message_count + 1,
                last_updated = %s
                WHERE session_id = %s
                """
                params = (new_summary, datetime.now(), session_id)
            else:
                # Create new summary
                query = """
                INSERT INTO session_summaries
                (session_id, summary, message_count, created_at, last_updated)
                VALUES (%s, %s, 1, %s, %s)
                """
                params = (session_id, new_summary, datetime.now(), datetime.now())
            
            execute_query(query, params, fetch=False)
            logger.info(f"Updated summary for session {session_id}")
            
            return True
            
        except Exception as e:
            logger.error(f"Error updating summary: {e}")
            return False
    
    def _generate_updated_summary(
        self,
        existing_summary: Optional[str],
        new_message: str,
        role: str
    ) -> Optional[str]:
        """
        Generate an updated summary using Groq Llama 3.3.
        
        Args:
            existing_summary: Previous summary or None
            new_message: New message to incorporate
            role: 'user' or 'assistant'
            
        Returns:
            Updated summary text
        """
        try:
            if existing_summary:
                # Incremental update prompt
                system_prompt = "You are a conversation summarizer."
                user_prompt = f"""Your task is to update an existing conversation summary with new information.

**Current Summary:**
{existing_summary}

**New Message:**
{role.capitalize()}: {new_message}

**Instructions:**
1. Update the summary to include the key information from the new message
2. Maintain continuity with the existing summary
3. Keep the summary concise (2-4 sentences maximum)
4. Focus on:
   - User's main questions and intents
   - Key data points discussed (products, prices, categories, etc.)
   - Important context that would help answer future questions
5. Remove redundant information
6. Use present tense and third person perspective

**Updated Summary:**"""
            else:
                # First message - create initial summary
                system_prompt = "You are a conversation summarizer."
                user_prompt = f"""Create a concise summary of this conversation start.

**First Message:**
{role.capitalize()}: {new_message}

**Instructions:**
1. Create a brief summary (1-2 sentences)
2. Capture the user's intent or the assistant's initial response
3. Focus on key entities and context
4. Use present tense and third person perspective

**Summary:**"""
            
            # Generate with Groq
            response = self.groq_client.chat.completions.create(
                model=GROQ_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.3,
                max_tokens=300
            )
            
            summary = response.choices[0].message.content.strip()
            
            logger.info(f"Generated summary: {summary[:100]}...")
            return summary
            
        except Exception as e:
            logger.error(f"Error generating summary with Groq: {e}")
            return None
    
    def clear_summary(self, session_id: str) -> bool:
        """
        Clear the summary for a session.
        
        Args:
            session_id: Session identifier
            
        Returns:
            True if successful
        """
        try:
            query = "DELETE FROM session_summaries WHERE session_id = %s"
            execute_query(query, (session_id,), fetch=False)
            
            logger.info(f"Cleared summary for session {session_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error clearing summary: {e}")
            return False
    
    def get_summary_stats(self, session_id: str) -> Optional[Dict]:
        """
        Get statistics about a session summary.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Dictionary with stats or None
        """
        try:
            query = """
            SELECT session_id, message_count, created_at, last_updated
            FROM session_summaries
            WHERE session_id = %s
            """
            
            results = execute_query(query, (session_id,))
            
            if results and len(results) > 0:
                return results[0]
            
            return None
            
        except Exception as e:
            logger.error(f"Error retrieving summary stats: {e}")
            return None
