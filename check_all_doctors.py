from app import create_app
from models import Doctor

def check():
    app = create_app()
    with app.app_context():
        doctors = Doctor.query.all()
        print(f"Count: {len(doctors)}")
        for d in doctors:
            print(f"- {d.name} (ID: {d.id})")

if __name__ == "__main__":
    check()
