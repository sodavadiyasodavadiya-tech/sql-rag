
"""
SQLite Setup Script for Hugging Face Spaces Deployment.
This script initializes a SQLite database from the Excel file and creates necessary tables.
Run this once during the build process or startup.
"""

import sqlite3
import pandas as pd
import os
import logging
from config import SQLITE_DB_PATH

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

EXCEL_FILE = "footwear_product_master_1000_rag_optimized.xlsx"

def setup_sqlite_db():
    """Initialize SQLite database."""
    print(f"Initializing SQLite database at {SQLITE_DB_PATH}...")
    
    # 0. Connect to database
    conn = sqlite3.connect(SQLITE_DB_PATH)
    cursor = conn.cursor()
    
    # 1. Create chat_history table
    print("Creating chat_history table...")
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS chat_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT NOT NULL,
        user_id TEXT DEFAULT 'anonymous',
        role TEXT NOT NULL,
        message TEXT NOT NULL,
        detected_language TEXT,
        sql_query TEXT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    );
    """)
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_session_id ON chat_history (session_id);")
    
    # 2. Create session_summaries table
    print("Creating session_summaries table...")
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS session_summaries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT NOT NULL UNIQUE,
        summary TEXT NOT NULL,
        message_count INTEGER DEFAULT 0,
        last_updated DATETIME DEFAULT CURRENT_TIMESTAMP,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    );
    """)
    
    # 3. Load Footwear Data from Excel
    print(f"Loading data from {EXCEL_FILE}...")
    if os.path.exists(EXCEL_FILE):
        try:
            df = pd.read_excel(EXCEL_FILE)
            
            # Clean column names (replace spaces with underscores, lowercase)
            df.columns = [c.lower().replace(' ', '_') for c in df.columns]
            
            # Write to SQLite
            # if_exists='replace' will drop the table if it exists and recreate it
            df.to_sql('footwear', conn, if_exists='replace', index=False)
            
            # Create helpful indices
            print("Creating indices for footwear table...")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_brand ON footwear (brand);")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_category ON footwear (category);")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_price ON footwear (price);")
            
            print(f"Successfully loaded {len(df)} rows into 'footwear' table.")
            
        except Exception as e:
            print(f"Error loading Excel file: {e}")
    else:
        print(f"Warning: Excel file {EXCEL_FILE} not found. Skipping data load.")
    
    conn.commit()
    conn.close()
    print("SQLite setup complete!")

if __name__ == "__main__":
    setup_sqlite_db()
