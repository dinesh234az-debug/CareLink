import sqlite3
import os

def check_schema():
    db_path = os.path.join(os.path.dirname(__file__), 'carelink.db')
    if not os.path.exists(db_path):
        print("Database not found.")
        return

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='doctor'")
    print(cursor.fetchone()[0])
    conn.close()

if __name__ == "__main__":
    check_schema()
