"""
SQL Validator Module
Validates SQL queries for safety and correctness before execution.
"""

import logging
import re
from config import BLOCKED_SQL_KEYWORDS

logger = logging.getLogger(__name__)


class SQLValidator:
    """
    Validates SQL queries to ensure they are safe to execute.
    Blocks dangerous operations and validates syntax.
    """
    
    def __init__(self):
        self.blocked_keywords = BLOCKED_SQL_KEYWORDS
    
    def validate_sql(self, sql: str) -> tuple[bool, str]:
        """
        Validate SQL query for safety and correctness.
        
        Args:
            sql: SQL query to validate
            
        Returns:
            Tuple of (is_valid: bool, error_message: str)
        """
        if not sql or sql == "CANNOT_GENERATE_SQL":
            return False, "Cannot generate SQL query for this question"
        
        # Convert to uppercase for keyword checking
        sql_upper = sql.upper()
        
        # Check if query starts with SELECT
        if not sql_upper.strip().startswith("SELECT"):
            return False, "Only SELECT queries are allowed for safety reasons"
        
        # Check for blocked keywords
        for keyword in self.blocked_keywords:
            # Use word boundaries to avoid false positives
            pattern = r'\b' + keyword + r'\b'
            if re.search(pattern, sql_upper):
                return False, f"Query contains blocked keyword: {keyword}. Only read-only SELECT queries are allowed."
        
        # Check for semicolons (to prevent query chaining)
        if ';' in sql:
            return False, "Semicolons are not allowed in queries to prevent SQL injection"
        
        # Check for multiple statements
        if sql_upper.count('SELECT') > 1:
            # Allow subqueries but check they're properly nested
            # This is a simple check - could be enhanced
            if sql.count('(') != sql.count(')'):
                return False, "Unbalanced parentheses in query"
        
        # Basic syntax validation
        if not self._basic_syntax_check(sql):
            return False, "Query has invalid syntax"
        
        logger.info(f"SQL validation passed: {sql}")
        return True, None
    
    def _basic_syntax_check(self, sql: str) -> bool:
        """
        Perform basic syntax validation.
        
        Args:
            sql: SQL query
            
        Returns:
            True if basic syntax is valid
        """
        # Check for balanced parentheses
        if sql.count('(') != sql.count(')'):
            return False
        
        # Check for balanced quotes
        single_quotes = sql.count("'")
        if single_quotes % 2 != 0:
            return False
        
        double_quotes = sql.count('"')
        if double_quotes % 2 != 0:
            return False
        
        # Must contain FROM clause for SELECT queries
        if 'SELECT' in sql.upper() and 'FROM' not in sql.upper():
            # Allow SELECT without FROM for simple expressions like SELECT 1
            if not re.search(r'SELECT\s+[\d\+\-\*/\s]+$', sql.upper()):
                return False
        
        return True
    
    def sanitize_input(self, user_input: str) -> str:
        """
        Sanitize user input to prevent injection attacks.
        
        Args:
            user_input: Raw user input
            
        Returns:
            Sanitized input
        """
        # Remove potentially dangerous characters
        # This is a basic sanitization - the main protection is in query validation
        sanitized = user_input.strip()
        
        # Remove null bytes
        sanitized = sanitized.replace('\x00', '')
        
        return sanitized
