
import sqlite3

def check_doctors():
    conn = sqlite3.connect('carelink.db')
    cursor = conn.cursor()
    
    print("--- Doctors ---")
    cursor.execute("SELECT id, name, email, user_id FROM doctor")
    doctors = cursor.fetchall()
    for dr in doctors:
        print(f"ID: {dr[0]}, Name: {dr[1]}, Email: {dr[2]}, User ID: {dr[3]}")
        
    print("\n--- Users (Doctors) ---")
    cursor.execute("SELECT id, email, role FROM user WHERE role = 'doctor'")
    users = cursor.fetchall()
    for user in users:
        print(f"ID: {user[0]}, Email: {user[1]}, Role: {user[2]}")
        
    conn.close()

if __name__ == "__main__":
    check_doctors()
