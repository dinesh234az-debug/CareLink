from app import create_app
from sqlalchemy import text
from extensions import db

def check_and_add_column():
    app = create_app()
    with app.app_context():
        # Check if column exists
        try:
            db.session.execute(text("SELECT signature_data FROM doctor LIMIT 1"))
            print("Column 'signature_data' already exists.")
        except Exception:
            print("Adding column 'signature_data' to 'doctor' table...")
            db.session.execute(text("ALTER TABLE doctor ADD COLUMN signature_data TEXT"))
            db.session.commit()
            print("Successfully added 'signature_data' column.")

if __name__ == "__main__":
    check_and_add_column()
