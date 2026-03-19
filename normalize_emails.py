from app import create_app
from extensions import db
from models import User, Doctor

def normalize_emails():
    app = create_app()
    with app.app_context():
        print("Normalizing emails in User table...")
        users = User.query.all()
        for u in users:
            old_email = u.email
            new_email = u.email.strip().lower()
            if old_email != new_email:
                u.email = new_email
                print(f"  Updated User {u.id}: '{old_email}' -> '{new_email}'")
        
        print("Normalizing emails in Doctor table...")
        doctors = Doctor.query.all()
        for d in doctors:
            old_email = d.email
            new_email = d.email.strip().lower()
            if old_email != new_email:
                d.email = new_email
                print(f"  Updated Doctor {d.id}: '{old_email}' -> '{new_email}'")
        
        try:
            db.session.commit()
            print("Normalization completed successfully.")
        except Exception as e:
            db.session.rollback()
            print(f"Error during commit: {e}")

if __name__ == "__main__":
    normalize_emails()
