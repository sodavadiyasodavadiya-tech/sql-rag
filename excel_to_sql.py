"""
Excel to SQL Converter
Converts Excel file to MySQL table creation and insert statements
"""

import pandas as pd
import os
from datetime import datetime

def excel_to_sql(excel_file_path, table_name='footwear'):
    """
    Convert Excel file to SQL CREATE TABLE and INSERT statements
    
    Args:
        excel_file_path: Path to Excel file
        table_name: Name for the SQL table
    """
    
    # Read Excel file
    print(f"Reading Excel file: {excel_file_path}")
    df = pd.read_excel(excel_file_path)
    
    print(f"Found {len(df)} rows and {len(df.columns)} columns")
    print(f"Columns: {list(df.columns)}")
    
    # Generate SQL file
    sql_file = f"{table_name}_setup.sql"
    
    with open(sql_file, 'w', encoding='utf-8') as f:
        # Write header
        f.write("-- ============================================\n")
        f.write(f"-- {table_name.upper()} Table Setup\n")
        f.write(f"-- Generated from Excel file: {os.path.basename(excel_file_path)}\n")
        f.write(f"-- Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("-- ============================================\n\n")
        
        f.write("USE task6;\n\n")
        
        # Drop table if exists
        f.write(f"DROP TABLE IF EXISTS {table_name};\n\n")
        
        # Create table
        f.write(f"CREATE TABLE {table_name} (\n")
        f.write(f"    id INT AUTO_INCREMENT PRIMARY KEY,\n")
        
        # Analyze columns and generate schema
        for idx, col in enumerate(df.columns):
            col_name = col.lower().replace(' ', '_').replace('-', '_').replace('(', '').replace(')', '')
            
            # Determine data type
            sample_values = df[col].dropna()
            if len(sample_values) == 0:
                col_type = "VARCHAR(255)"
            else:
                sample = sample_values.iloc[0]
                
                if pd.api.types.is_integer_dtype(df[col]):
                    col_type = "INT"
                elif pd.api.types.is_float_dtype(df[col]):
                    col_type = "DECIMAL(10, 2)"
                elif pd.api.types.is_datetime64_any_dtype(df[col]):
                    col_type = "DATE"
                elif pd.api.types.is_bool_dtype(df[col]):
                    col_type = "BOOLEAN"
                else:
                    # Check max length for VARCHAR
                    max_len = df[col].astype(str).str.len().max()
                    if max_len > 255:
                        col_type = "TEXT"
                    else:
                        col_type = f"VARCHAR({min(max(max_len, 50), 255)})"
            
            f.write(f"    {col_name} {col_type}")
            if idx < len(df.columns) - 1:
                f.write(",\n")
            else:
                f.write("\n")
        
        f.write(") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;\n\n")
        
        # Insert data
        f.write(f"-- Insert data ({len(df)} rows)\n")
        
        for idx, row in df.iterrows():
            col_names = [col.lower().replace(' ', '_').replace('-', '_').replace('(', '').replace(')', '') 
                        for col in df.columns]
            
            f.write(f"INSERT INTO {table_name} ({', '.join(col_names)}) VALUES (")
            
            values = []
            for val in row:
                if pd.isna(val):
                    values.append("NULL")
                elif isinstance(val, (int, float)):
                    values.append(str(val))
                elif isinstance(val, datetime):
                    values.append(f"'{val.strftime('%Y-%m-%d')}'")
                else:
                    # Escape single quotes
                    val_str = str(val).replace("'", "''")
                    values.append(f"'{val_str}'")
            
            f.write(", ".join(values))
            f.write(");\n")
        
        f.write(f"\n-- Verify data\n")
        f.write(f"SELECT COUNT(*) as total_records FROM {table_name};\n")
        f.write(f"SELECT * FROM {table_name} LIMIT 5;\n")
    
    print(f"\n✓ SQL file generated: {sql_file}")
    print(f"\nNext steps:")
    print(f"1. Review the generated SQL file: {sql_file}")
    print(f"2. Run: python setup_db_script.py (to ensure database exists)")
    print(f"3. Run: mysql -u root -p task6 < {sql_file}")
    print(f"   OR use the import script below")
    
    return sql_file


def import_sql_file(sql_file):
    """Import the generated SQL file into MySQL"""
    import mysql.connector
    from dotenv import load_dotenv
    
    load_dotenv()
    
    config = {
        'host': os.getenv('DB_HOST', '127.0.0.1'),
        'user': os.getenv('DB_USER', 'root'),
        'password': os.getenv('DB_PASSWORD', ''),
        'database': os.getenv('DB_NAME', 'task6'),
        'port': int(os.getenv('DB_PORT', 3306))
    }
    
    print(f"\nImporting {sql_file} into MySQL...")
    
    try:
        conn = mysql.connector.connect(**config)
        cursor = conn.cursor()
        
        with open(sql_file, 'r', encoding='utf-8') as f:
            sql_script = f.read()
        
        for result in cursor.execute(sql_script, multi=True):
            if result.with_rows:
                rows = result.fetchall()
                for row in rows:
                    print(row)
            else:
                print(f"Affected rows: {result.rowcount}")
        
        conn.commit()
        print("✓ Import completed successfully!")
        
    except Exception as e:
        print(f"✗ Error: {e}")
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python excel_to_sql.py <excel_file_path> [table_name]")
        print("\nExample:")
        print("  python excel_to_sql.py footwear_data.xlsx")
        print("  python excel_to_sql.py footwear_data.xlsx footwear")
        sys.exit(1)
    
    excel_file = sys.argv[1]
    table_name = sys.argv[2] if len(sys.argv) > 2 else 'footwear'
    
    if not os.path.exists(excel_file):
        print(f"Error: File not found: {excel_file}")
        sys.exit(1)
    
    # Convert Excel to SQL
    sql_file = excel_to_sql(excel_file, table_name)
    
    # Ask if user wants to import
    response = input("\nDo you want to import this into MySQL now? (y/n): ")
    if response.lower() == 'y':
        import_sql_file(sql_file)
