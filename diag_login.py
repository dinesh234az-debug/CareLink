from app import create_app
from extensions import db, bcrypt
from models import User, Doctor

def diag():
    app = create_app()
    with app.app_context():
        print("--- Diagnostic Report ---")
        doctors = Doctor.query.all()
        for dr in doctors:
            user = User.query.get(dr.user_id) if dr.user_id else None
            print(f"Doctor: {dr.name} (ID: {dr.id})")
            print(f"  Email in Doctor table: {dr.email}")
            if user:
                print(f"  Linked User Email: {user.email}")
                print(f"  User Role: {user.role}")
                # Check if we can verify a known "test" password if the user wants
                # But for now, let's just check if the emails match
                if dr.email != user.email:
                    print(f"  !!! ERROR: Emails do not match! User table has {user.email}")
            else:
                print("  !!! ERROR: No linked user found!")
        print("-------------------------")

if __name__ == "__main__":
    diag()
