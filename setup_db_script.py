import mysql.connector
from dotenv import load_dotenv
import os

load_dotenv()

# Build config from env but exclude DB_NAME initially to create it
config = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'port': int(os.getenv('DB_PORT', 3306))
}

print("Connecting to MySQL...")
try:
    conn = mysql.connector.connect(**config)
    cursor = conn.cursor()
    
    with open('database_setup.sql', 'r') as f:
        sql_script = f.read()
    
    print("Executing database_setup.sql...")
    # Execute commands one by one or using multi=True
    # multi=True returns an iterator
    for result in cursor.execute(sql_script, multi=True):
        if result.with_rows:
            print(f"Result: {len(result.fetchall())} rows")
        else:
            print(f"Affected rows: {result.rowcount}")
            
    conn.commit()
    print("Database setup completed successfully.")
    
except Exception as e:
    print(f"Error: {e}")
finally:
    if 'conn' in locals() and conn.is_connected():
        cursor.close()
        conn.close()
