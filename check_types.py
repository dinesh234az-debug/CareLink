from app import create_app
from models import Patient, Appointment, Laboratory, Ward
from datetime import datetime

app = create_app()
with app.app_context():
    models = [Patient, Appointment, Laboratory, Ward]
    for model in models:
        print(f"Checking {model.__name__}...")
        first = model.query.first()
        if first:
            print(f"  First record created_at: {first.created_at} type: {type(first.created_at)}")
        else:
            print("  No records found.")
