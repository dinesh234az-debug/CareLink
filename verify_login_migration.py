import sqlite3
import os

def verify_migration():
    db_path = os.path.join(os.path.dirname(__file__), 'carelink.db')
    if not os.path.exists(db_path):
        print("Database not found.")
        return

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    print("--- Doctor Table ---")
    cursor.execute("SELECT id, name, email, user_id FROM doctor")
    doctors = cursor.fetchall()
    for dr in doctors:
        print(dr)

    print("\n--- User Table (Doctor entries only) ---")
    cursor.execute("SELECT id, email, role FROM user WHERE role='doctor'")
    users = cursor.fetchall()
    for u in users:
        print(u)

    # Check for consistency
    missing_users = [dr for dr in doctors if dr[3] is None]
    if missing_users:
        print(f"\nWARNING: {len(missing_users)} doctors are missing user_id linkage!")
    else:
        print("\nAll doctors successfully linked to user accounts.")

    conn.close()

if __name__ == "__main__":
    verify_migration()
