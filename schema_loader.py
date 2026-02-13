"""
Schema Loader Module
Retrieves and caches database schema information for schema-aware SQL generation.
"""

import logging
from typing import Dict, List, Any
from db_connection import execute_query
from config import DB_TYPE

logger = logging.getLogger(__name__)


class SchemaLoader:
    """
    Loads and caches database schema information.
    Provides schema context for LLM-based SQL generation.
    Supports both MySQL and SQLite.
    """
    
    def __init__(self):
        self._schema_cache: Dict = {}
    
    def get_all_tables(self) -> List[str]:
        """Get list of all tables in the database (MySQL or SQLite)."""
        try:
            if DB_TYPE == 'sqlite':
                query = "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
                results = execute_query(query)
                # Results are list of dicts like [{'name': 'table1'}, ...]
                tables = [row['name'] for row in results]
            else:
                # MySQL
                query = "SHOW TABLES"
                results = execute_query(query)
                tables = [list(row.values())[0] for row in results]
                
            logger.info(f"Found {len(tables)} tables in database")
            return tables
        except Exception as e:
            logger.error(f"Error fetching tables: {e}")
            return []
    
    def get_table_schema(self, table_name: str) -> List[Dict[str, Any]]:
        """Get schema information for a specific table (MySQL or SQLite)."""
        try:
            if DB_TYPE == 'sqlite':
                query = f"PRAGMA table_info({table_name})"
                # Returns columns: cid, name, type, notnull, dflt_value, pk
                results = execute_query(query)
                
                # Transform to match MySQL 'DESCRIBE' format for consistency
                # MySQL: Field, Type, Null, Key, Default, Extra
                columns = []
                for row in results:
                    columns.append({
                        'Field': row['name'],
                        'Type': row['type'],
                        'Null': 'NO' if row['notnull'] else 'YES',
                        'Key': 'PRI' if row['pk'] else '',
                        'Default': row['dflt_value'],
                        'Extra': ''
                    })
                return columns
            else:
                # MySQL
                query = f"DESCRIBE {table_name}"
                columns = execute_query(query)
                return columns
                
        except Exception as e:
            logger.error(f"Error fetching schema for table '{table_name}': {e}")
            return []
    
    def get_full_schema(self) -> Dict[str, List[Dict]]:
        """
        Get complete database schema for all tables.
        
        Returns:
            Dictionary mapping table names to their column information
        """
        if self._schema_cache:
            return self._schema_cache
        
        tables = self.get_all_tables()
        schema = {}
        
        for table in tables:
            schema[table] = self.get_table_schema(table)
        
        self._schema_cache = schema
        logger.info(f"Cached schema for {len(schema)} tables")
        return schema
    
    def _get_distinct_values(self, table_name: str, column_name: str, limit: int = 20) -> List[str]:
        """
        Get distinct values for a column to aid LLM understanding.
        """
        try:
            query = f"SELECT DISTINCT {column_name} FROM {table_name} LIMIT {limit}"
            results = execute_query(query)
            values = [str(list(row.values())[0]) for row in results if row]
            return values
        except Exception:
            return []

    def get_schema_as_text(self) -> str:
        """
        Get database schema formatted as text for LLM context.
        Includes distinct values for categorical columns.
        
        Returns:
            Formatted schema description
        """
        schema = self.get_full_schema()
        schema_text = "Database Schema:\n\n"
        
        # Columns that benefit from showing sample values
        categorical_columns = ['brand', 'category', 'sub_category', 'gender', 'color', 'material', 'country_of_origin']
        
        for table_name, columns in schema.items():
            schema_text += f"Table: {table_name}\n"
            schema_text += "Columns:\n"
            
            for col in columns:
                col_name = col.get('Field', '')
                col_type = col.get('Type', '')
                col_null = col.get('Null', '')
                col_key = col.get('Key', '')
                col_extra = col.get('Extra', '')
                
                schema_text += f"  - {col_name} ({col_type})"
                
                if col_key == 'PRI':
                    schema_text += " [PRIMARY KEY]"
                elif col_key == 'MUL':
                    schema_text += " [FOREIGN KEY]"
                
                if col_null == 'NO':
                    schema_text += " [NOT NULL]"
                
                if col_extra:
                    schema_text += f" [{col_extra}]"
                
                # Add distinct values for categorical columns
                if col_name in categorical_columns:
                    values = self._get_distinct_values(table_name, col_name)
                    if values:
                        schema_text += f"\n    Possible values: {', '.join(values)}"
                
                schema_text += "\n"
            
            schema_text += "\n"
        
        return schema_text
    
    def refresh_schema(self):
        """
        Clear cache and reload schema from database.
        """
        self._schema_cache = {}
        self.get_full_schema()
        logger.info("Schema cache refreshed")
