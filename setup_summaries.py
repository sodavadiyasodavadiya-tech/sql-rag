"""
Setup script to create session_summaries table
Run this to set up the continuous summarization feature
"""

import mysql.connector
from config import DB_CONFIG
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def setup_session_summaries():
    """Create the session_summaries table"""
    try:
        # Connect to database
        connection = mysql.connector.connect(**DB_CONFIG)
        cursor = connection.cursor()
        
        # Create table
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
        
        cursor.execute(create_table_query)
        connection.commit()
        
        logger.info("✅ session_summaries table created successfully!")
        
        # Verify
        cursor.execute("SHOW TABLES LIKE 'session_summaries'")
        result = cursor.fetchone()
        
        if result:
            logger.info("✅ Table verified in database")
            
            # Show table structure
            cursor.execute("DESCRIBE session_summaries")
            columns = cursor.fetchall()
            
            logger.info("\nTable Structure:")
            for col in columns:
                logger.info(f"  - {col[0]}: {col[1]}")
        
        cursor.close()
        connection.close()
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Error setting up session_summaries table: {e}")
        return False


if __name__ == "__main__":
    print("=" * 60)
    print("Setting up Continuous Summarization Feature")
    print("=" * 60)
    
    success = setup_session_summaries()
    
    if success:
        print("\n✅ Setup completed successfully!")
        print("\nThe chatbot will now:")
        print("  1. Automatically create summaries as conversations progress")
        print("  2. Use summaries for context instead of raw messages")
        print("  3. Update summaries incrementally for efficiency")
        print("\nYou can now run your chatbot application.")
    else:
        print("\n❌ Setup failed. Please check the error messages above.")
