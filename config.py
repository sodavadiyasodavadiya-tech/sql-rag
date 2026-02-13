"""
Configuration module for the multilingual MySQL chatbot system.
Loads environment variables and provides centralized configuration.
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Groq API Configuration
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Gemini API Configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
# MySQL Database Configuration
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", "Root@12345"),
    "database": os.getenv("DB_NAME", "task6"),
    "port": int(os.getenv("DB_PORT", "3306"))
}

# Database Type Configuration
# Options: 'mysql', 'sqlite'
DB_TYPE = os.getenv("DB_TYPE", "mysql").lower()
SQLITE_DB_PATH = os.getenv("SQLITE_DB_PATH", "footwear.db")

# Chat Memory Configuration
MAX_CONTEXT_MESSAGES = int(os.getenv("MAX_CONTEXT_MESSAGES", "10"))

# SQL Validation - Blocked Keywords
BLOCKED_SQL_KEYWORDS = [
    "DROP", "DELETE", "UPDATE", "INSERT", "ALTER", 
    "CREATE", "TRUNCATE", "GRANT", "REVOKE", "EXEC"
]

# LLM Configuration
# Groq Models
GROQ_MODEL = "llama-3.3-70b-versatile"  # Fast and powerful Llama model
LLM_MODEL = "llama-3.3-70b-versatile"  # Backward compatibility
LLM_TEMPERATURE = 0.1  # Low temperature for more deterministic SQL generation

# Gemini Models
GEMINI_MODEL = "gemini-1.5-flash"  # Gemini 1.5 Flash for answer generation
