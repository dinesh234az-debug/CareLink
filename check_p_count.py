from app import create_app
from models import Patient

def check():
    app = create_app()
    with app.app_context():
        count = Patient.query.count()
        print(f"Total patients: {count}")

if __name__ == "__main__":
    check()
