from app import create_app
from extensions import db, bcrypt
from models import User, Doctor

def audit_logins():
    app = create_app()
    with app.app_context():
        print("--- Login Audit ---")
        doctors = Doctor.query.all()
        for dr in doctors:
            user = User.query.get(dr.user_id) if dr.user_id else None
            if user:
                print(f"Doctor: {dr.name} | Email: {dr.email} | UserID: {dr.user_id}")
                print(f"  User Email: {user.email}")
                # Check if the password hash looks valid (starts with $2b$)
                is_valid_hash = user.password.startswith('$2b$')
                print(f"  Password Hash Valid Format: {is_valid_hash}")
                if dr.email != user.email:
                    print(f"  !!! SYNC ERROR: Emails differ!")
            else:
                print(f"Doctor: {dr.name} | Email: {dr.email} | !!! NO USER LINKED")
        print("-------------------")

if __name__ == "__main__":
    audit_logins()
