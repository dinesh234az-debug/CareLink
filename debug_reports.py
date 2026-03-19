from app import app
from models import Patient, Appointment, Billing, Ward
from sqlalchemy import func
import json

with app.app_context():
    from extensions import db
    
    # 1. Patient Demographics (Gender)
    demographics_data = db.session.query(Patient.gender, func.count(Patient.id)).group_by(Patient.gender).all()
    print("--- Demographics ---")
    print(demographics_data)

    # 2. Appointments Status
    app_status_data = db.session.query(Appointment.status, func.count(Appointment.id)).group_by(Appointment.status).all()
    print("\n--- Appointments ---")
    print(app_status_data)

    # 3. Billing Revenue (Paid vs Unpaid totals)
    billing_data = db.session.query(Billing.status, func.sum(Billing.amount)).group_by(Billing.status).all()
    print("\n--- Billing ---")
    print(billing_data)

    # 4. Ward Occupancy (Admitted vs Discharged)
    ward_data = db.session.query(Ward.status, func.count(Ward.id)).group_by(Ward.status).all()
    print("\n--- Ward ---")
    print(ward_data)
