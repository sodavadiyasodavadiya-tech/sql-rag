"""
Database Connection Module
Handles MySQL database connections with connection pooling and error handling.
"""

import mysql.connector
from mysql.connector import pooling, Error
import sqlite3
from typing import Optional, List, Dict, Any, Union
import logging
import os
import re
from config import DB_CONFIG, DB_TYPE, SQLITE_DB_PATH

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DatabaseConnection:
    """
    Manages database connections for MySQL (pooled) and SQLite (direct).
    Provides a unified interface for database interactions.
    """
    
    _connection_pool: Optional[pooling.MySQLConnectionPool] = None
    
    @classmethod
    def initialize_pool(cls, pool_name: str = "mysql_pool", pool_size: int = 5):
        """Initialize the connection pool for MySQL."""
        if DB_TYPE == 'sqlite':
            return  # No pool needed for SQLite
            
        if cls._connection_pool is None:
            try:
                cls._connection_pool = pooling.MySQLConnectionPool(
                    pool_name=pool_name,
                    pool_size=pool_size,
                    pool_reset_session=True,
                    **DB_CONFIG
                )
                logger.info(f"MySQL connection pool '{pool_name}' initialized successfully")
            except Error as e:
                logger.error(f"Error creating MySQL connection pool: {e}")
                raise
    
    @classmethod
    def get_connection(cls):
        """Get a database connection based on configured type."""
        if DB_TYPE == 'sqlite':
            try:
                # Connect to SQLite database file
                # check_same_thread=False allows sharing connection across threads (use with caution)
                conn = sqlite3.connect(SQLITE_DB_PATH, check_same_thread=False)
                # Enable foreign keys
                conn.execute("PRAGMA foreign_keys = ON")
                # Return rows as dictionaries
                conn.row_factory = sqlite3.Row
                return conn
            except sqlite3.Error as e:
                logger.error(f"Error connecting to SQLite database: {e}")
                raise

        # MySQL Connection
        if cls._connection_pool is None:
            cls.initialize_pool()
        
        try:
            connection = cls._connection_pool.get_connection()
            return connection
        except Error as e:
            logger.error(f"Error getting MySQL connection from pool: {e}")
            raise
    
    @staticmethod
    def test_connection() -> bool:
        """Test database connectivity."""
        try:
            conn = DatabaseConnection.get_connection()
            if DB_TYPE == 'sqlite':
                cursor = conn.cursor()
                cursor.execute("SELECT 1")
                cursor.fetchone()
            else:
                cursor = conn.cursor()
                cursor.execute("SELECT 1")
                cursor.fetchone()
            
            cursor.close()
            conn.close()
            logger.info(f"{DB_TYPE.upper()} database connection test successful")
            return True
        except Exception as e:
            logger.error(f"Database connection test failed: {e}")
            return False

def _convert_query_params(query: str, params: tuple) -> tuple:
    """
    Convert MySQL parameter style (%s) to SQLite style (?) if needed.
    """
    if DB_TYPE == 'sqlite':
        # Replace %s with ?
        query = query.replace('%s', '?')
    return query, params

def execute_query(query: str, params: tuple = None, fetch: bool = True) -> Union[List[Dict[str, Any]], int, None]:
    """
    Execute a SQL query safely with proper error handling and cross-database compatibility.
    
    Args:
        query: SQL query to execute (use %s for placeholders)
        params: Query parameters
        fetch: Whether to fetch results (True for SELECT)
    
    Returns:
        List of dicts if fetch=True, otherwise lastrowid/affected rows
    """
    connection = None
    cursor = None
    
    try:
        connection = DatabaseConnection.get_connection()
        
        if DB_TYPE == 'sqlite':
            cursor = connection.cursor()
            query, params = _convert_query_params(query, params)
        else:
            # MySQL returns dicts if configured
            cursor = connection.cursor(dictionary=True)
        
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        
        if fetch:
            if DB_TYPE == 'sqlite':
                # SQLite rows need conversion to dict
                rows = cursor.fetchall()
                results = [dict(row) for row in rows]
                return results
            else:
                results = cursor.fetchall()
                return results
        else:
            connection.commit()
            return cursor.lastrowid
            
    except Exception as e:
        logger.error(f"Error executing query: {e}")
        logger.error(f"Query: {query}")
        if connection:
            if DB_TYPE == 'sqlite':
                connection.rollback()
            else:
                connection.rollback()
        raise
        
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()
