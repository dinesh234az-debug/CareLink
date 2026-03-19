from app import create_app
from models import Doctor

def check():
    app = create_app()
    with app.app_context():
        count = Doctor.query.count()
        print(f"Total doctors in database: {count}")
        doctors = Doctor.query.all()
        for dr in doctors:
            print(f"- ID: {dr.id}, Name: {dr.name}, Email: {dr.email}, Days: {dr.available_days}")

if __name__ == "__main__":
    check()
