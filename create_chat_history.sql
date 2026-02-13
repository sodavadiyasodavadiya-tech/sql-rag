-- Create chat_history table for task6 database
USE task6;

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
    INDEX idx_timestamp (timestamp),
    INDEX idx_user_id (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Verify table was created
SHOW TABLES;

SELECT 'chat_history table created successfully!' as status;
