import sqlite3
import os
from flask_bcrypt import Bcrypt
from flask import Flask

def migrate():
    db_path = os.path.join(os.path.dirname(__file__), 'carelink.db')
    if not os.path.exists(db_path):
        print("Database not found.")
        return

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # 1. Add user_id column to doctor table if it doesn't exist
    try:
        cursor.execute("ALTER TABLE doctor ADD COLUMN user_id INTEGER REFERENCES user(id) UNIQUE")
        print("Added user_id column to doctor table.")
    except sqlite3.OperationalError:
        print("user_id column already exists in doctor table.")

    # 2. Find doctors without users
    cursor.execute("SELECT id, name, email FROM doctor WHERE user_id IS NULL")
    doctors = cursor.fetchall()

    if not doctors:
        print("No doctors found without user accounts.")
        conn.close()
        return

    # Initialize Bcrypt (requires a Flask app context for some versions, but standalone usually works)
    bcrypt = Bcrypt()
    default_password_hash = bcrypt.generate_password_hash('doctor123').decode('utf-8')

    for doc_id, name, email in doctors:
        print(f"Creating user for Doctor: {name} ({email})")
        
        # Check if user already exists with this email
        cursor.execute("SELECT id FROM user WHERE email = ?", (email,))
        existing_user = cursor.fetchone()
        
        if existing_user:
            user_id = existing_user[0]
            print(f"  User already exists with ID {user_id}. Linking...")
        else:
            # Create new user
            cursor.execute("INSERT INTO user (email, password, role) VALUES (?, ?, ?)", 
                           (email, default_password_hash, 'doctor'))
            user_id = cursor.lastrowid
            print(f"  Created new user with ID {user_id}.")

        # Link doctor to user
        cursor.execute("UPDATE doctor SET user_id = ? WHERE id = ?", (user_id, doc_id))

    conn.commit()
    conn.close()
    print("Migration completed successfully.")

if __name__ == "__main__":
    migrate()
