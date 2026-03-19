from app import create_app
from models import Patient, Appointment, Billing, Ward, Laboratory, Pharmacy, Prescription
from extensions import db

app = create_app()
with app.app_context():
    print("=== PATIENTS ===")
    patients = Patient.query.all()
    for p in patients:
        print(f"ID: {p.id}, Name: {p.name}")
    
    print("\n=== BILLS ===")
    bills = Billing.query.all()
    for b in bills:
        print(f"ID: {b.id}, PatientID: {b.patient_id}, Status: {b.status}, Amount: {b.amount}")
    
    print("\n=== APPOINTMENTS ===")
    appts = Appointment.query.all()
    for a in appts:
        print(f"ID: {a.id}, PatientID: {a.patient_id}, Status: {a.status}")

    print("\n=== PRESCRIPTIONS ===")
    prescriptions = Prescription.query.all()
    for p in prescriptions:
        print(f"ID: {p.id}, PatientID: {p.patient_id}, DrugID: {p.drug_id}, Qty: {p.quantity}")

    print("\n=== WARD ===")
    wards = Ward.query.all()
    for w in wards:
        print(f"ID: {w.id}, PatientID: {w.patient_id}, Status: {w.status}")

    print("\n=== LAB ===")
    labs = Laboratory.query.all()
    for l in labs:
        print(f"ID: {l.id}, PatientID: {l.patient_id}, Status: {l.status}")
