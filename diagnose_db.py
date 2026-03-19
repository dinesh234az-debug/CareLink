from app import create_app
from models import Patient, Appointment, Billing, Ward, Laboratory, Pharmacy, Prescription
from extensions import db

app = create_app()
with app.app_context():
    print(f"Patients: {Patient.query.count()}")
    print(f"Appointments: {Appointment.query.count()}")
    print(f"Bills: {Billing.query.count()}")
    print(f"Ward Admissions: {Ward.query.count()}")
    print(f"Lab Tests: {Laboratory.query.count()}")
    print(f"Drugs in Pharmacy: {Pharmacy.query.count()}")
    print(f"Prescriptions: {Prescription.query.count()}")
