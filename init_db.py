import os
import sqlite3
from backend import create_app

def init_db():
    # Create instance directory if it doesn't exist
    os.makedirs('instance', exist_ok=True)
    
    # Connect to the database (this will create it if it doesn't exist)
    db_path = os.path.join('instance', 'app.db')
    conn = sqlite3.connect(db_path)
    
    # Read and execute the schema
    with open('backend/schema.sql', 'r', encoding='utf-8') as f:
        schema = f.read()
    
    conn.executescript(schema)
    conn.commit()
    conn.close()
    print(f"Database initialized at {os.path.abspath(db_path)}")

if __name__ == '__main__':
    # Initialize the database
    init_db()
    
    # Create and run the application
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)
