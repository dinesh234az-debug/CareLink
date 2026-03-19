import sqlite3

def check_schema():
    conn = sqlite3.connect('carelink.db')
    cursor = conn.cursor()
    tables = ['user', 'patient', 'doctor', 'staff', 'appointment', 'billing', 'laboratory', 'ward', 'vitals']
    for table in tables:
        print(f"--- TABLE: {table} ---")
        try:
            cursor.execute(f"PRAGMA table_info({table})")
            columns = cursor.fetchall()
            if not columns:
                print("  (Table does not exist or has no columns)")
                continue
            for col in columns:
                print(f"  Column: {col[1]:<25} Type: {col[2]}")
        except Exception as e:
            print(f"  Error accessing {table}: {e}")
    print("--- END OF SCHEMA ---")
    conn.close()

if __name__ == "__main__":
    check_schema()
