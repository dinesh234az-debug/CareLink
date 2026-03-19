from app import create_app
from models import Billing, Prescription, Pharmacy
from extensions import db

app = create_app()
with app.app_context():
    print("--- BILLS ---")
    bills = Billing.query.all()
    for b in bills:
        print(f"ID: {b.id}, Status: {b.status}, Amount: {b.amount}")
    
    print("\n--- PRESCRIPTIONS ---")
    prescriptions = Prescription.query.all()
    for p in prescriptions:
        drug_name = "Unknown"
        if p.drug:
            drug_name = p.drug.drug_name
        print(f"ID: {p.id}, Drug: {drug_name}, Quantity: {p.quantity}")

    print("\n--- PHARMACY ---")
    drugs = Pharmacy.query.all()
    for d in drugs:
        print(f"ID: {d.id}, Name: {d.name if hasattr(d, 'name') else d.drug_name}")
