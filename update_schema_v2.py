from app import create_app
from extensions import db
import sqlite3
import os

def update_schema():
    app = create_app()
    with app.app_context():
        # Using raw sqlite3 to add column if not exists
        db_path = os.path.join(app.instance_path, 'carelink.db')
        if not os.path.exists(db_path):
             # Try relative path if instance path doesn't work
             db_path = 'instance/carelink.db'
             if not os.path.exists(db_path):
                 db_path = 'carelink.db'
        
        print(f"Updating database at {db_path}...")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute("ALTER TABLE user ADD COLUMN reliability_score FLOAT DEFAULT 5.0")
            print("Added reliability_score to user table.")
        except sqlite3.OperationalError:
            print("reliability_score already exists in user table.")
            
        conn.commit()
        conn.close()
        print("Database schema update complete.")

if __name__ == "__main__":
    update_schema()
