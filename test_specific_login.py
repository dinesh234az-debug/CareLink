from app import create_app
from extensions import db, bcrypt
from models import User, Doctor
import sys

def test_login(email, password):
    app = create_app()
    with app.app_context():
        email = email.strip().lower()
        print(f"Testing login for: {email} with password: {password}")
        
        user = User.query.filter(db.func.lower(User.email) == email).first()
        if not user:
            print(f"  !!! FAILED: User '{email}' not found in database.")
            # List all users to see if there's a typo
            all_emails = [u.email for u in User.query.all()]
            print(f"  Existing users: {all_emails}")
            return

        print(f"  User found! ID: {user.id}, Role: {user.role}")
        print(f"  Stored Hash: {user.password}")
        
        # Test bcrypt
        is_valid = bcrypt.check_password_hash(user.password, password)
        if is_valid:
            print("  >>> SUCCESS: Password hash matches!")
        else:
            print("  >>> FAILED: Password hash does NOT match.")
            # Generate a new hash for the same password to compare
            new_hash = bcrypt.generate_password_hash(password).decode('utf-8')
            print(f"  New Hash for same password would be: {new_hash}")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python test_specific_login.py <email> <password>")
    else:
        test_login(sys.argv[1], sys.argv[2])
