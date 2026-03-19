import sqlite3
import os
import sys
from flask_bcrypt import Bcrypt

def migrate():
    db_path = os.path.join(os.path.dirname(__file__), 'carelink.db')
    if not os.path.exists(db_path):
        print("Database not found.")
        return

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # 1. Check if user_id column exists
    cursor.execute("PRAGMA table_info(doctor)")
    columns = [col[1] for col in cursor.fetchall()]
    
    if 'user_id' not in columns:
        print("Adding user_id column to doctor table...")
        try:
            # We skip UNIQUE for now to avoid issues if we need to rollback, but REFERENCES is good
            cursor.execute("ALTER TABLE doctor ADD COLUMN user_id INTEGER REFERENCES user(id)")
            conn.commit()
            print("Successfully added user_id column.")
        except Exception as e:
            print(f"Error adding column: {e}")
            conn.close()
            return
    else:
        print("user_id column already exists.")

    # 2. Find doctors without users
    cursor.execute("SELECT id, name, email FROM doctor WHERE user_id IS NULL")
    doctors = cursor.fetchall()

    if not doctors:
        print("No doctors found needing user accounts.")
    else:
        # Initialize Bcrypt
        bcrypt = Bcrypt()
        default_password_hash = bcrypt.generate_password_hash('doctor123').decode('utf-8')

        for doc_id, name, email in doctors:
            print(f"Processing Doctor: {name} ({email})")
            
            # Check if user already exists with this email
            cursor.execute("SELECT id FROM user WHERE email = ?", (email,))
            existing_user = cursor.fetchone()
            
            if existing_user:
                user_id = existing_user[0]
                print(f"  User already exists with ID {user_id}. Linking...")
            else:
                # Create new user
                try:
                    cursor.execute("INSERT INTO user (email, password, role) VALUES (?, ?, ?)", 
                                (email, default_password_hash, 'doctor'))
                    user_id = cursor.lastrowid
                    print(f"  Created new user with ID {user_id}.")
                except Exception as e:
                    print(f"  Error creating user: {e}")
                    continue

            # Link doctor to user
            try:
                cursor.execute("UPDATE doctor SET user_id = ? WHERE id = ?", (user_id, doc_id))
                print(f"  Linked doctor {doc_id} to user {user_id}.")
            except Exception as e:
                print(f"  Error linking doctor: {e}")

    conn.commit()
    conn.close()
    print("Migration finished.")

if __name__ == "__main__":
    migrate()
