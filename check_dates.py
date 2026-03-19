from app import create_app
from models import Billing, Appointment
from extensions import db
from datetime import datetime

app = create_app()
with app.app_context():
    print("--- Billing Dates ---")
    bills = Billing.query.limit(5).all()
    for b in bills:
        print(f"ID: {b.id}, Date: {b.date_issued}")
        
    print("\n--- Appointment Dates ---")
    appts = Appointment.query.limit(5).all()
    for a in appts:
        print(f"ID: {a.id}, Date: {a.appointment_date}")
