from app import create_app
from models import Appointment, Patient, Ward, Laboratory, Billing
from datetime import datetime

app = create_app()
with app.app_context():
    print("Checking Appointment.appointment_date:")
    appts = Appointment.query.all()
    for a in appts:
        print(f"  ID: {a.id} Date: {a.appointment_date} Type: {type(a.appointment_date)}")
    
    print("\nChecking Appointment.created_at:")
    for a in appts:
        print(f"  ID: {a.id} Created: {a.created_at} Type: {type(a.created_at)}")

    print("\nChecking Patient.created_at:")
    patients = Patient.query.all()
    for p in patients:
        print(f"  ID: {p.id} Name: {p.name} Created: {p.created_at} Type: {type(p.created_at)}")
