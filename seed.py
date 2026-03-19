from app import create_app
from extensions import db, bcrypt
from models import User, Patient, Doctor, Staff, Appointment, Laboratory, Ward, Pharmacy, Billing, Notification
from datetime import datetime, timedelta
import random

def seed_data():
    app = create_app()
    with app.app_context():
        # Clean up database
        db.drop_all()
        db.create_all()

        print("Seeding Users...")
        roles_and_users = [
            ('admin@carelink.in', 'admin@2026', 'administrator'),
            ('doctor@carelink.in', 'doctor@2026', 'doctor'),
            ('nurse@carelink.in', 'nurse@2026', 'nurse'),
            ('reception@carelink.in', 'reception@2026', 'receptionist'),
            ('pharmacy@carelink.in', 'pharmacy@2026', 'pharmacist'),
            ('patient@carelink.in', 'patient@2026', 'patient'),
        ]
        user_ids = []
        for email, password, role in roles_and_users:
            hashed_pw = bcrypt.generate_password_hash(password).decode('utf-8')
            new_user = User(email=email, password=hashed_pw, role=role)
            db.session.add(new_user)
            db.session.flush()
            user_ids.append(new_user.id)

        print("Seeding Doctors...")
        doctors = [
            Doctor(name="Rajesh Kumar", specialization="Cardiology", contact_number="9876543210", email="rajesh@carelink.in", available_days="Mon, Wed, Fri"),
            Doctor(name="Priya Sharma", specialization="Pediatrics", contact_number="9876543211", email="priya@carelink.in", available_days="Tue, Thu, Sat"),
            Doctor(name="Amit Patel", specialization="Orthopedics", contact_number="9876543212", email="amit@carelink.in", available_days="Mon, Tue, Wed"),
        ]
        for d in doctors: db.session.add(d)

        print("Seeding Patients...")
        patients = [
            Patient(name="Suresh Raina", age=35, gender="Male", contact_number="9000000001", address="Chennai, India", medical_history="Hypertension"),
            Patient(name="Deepika Padukone", age=32, gender="Female", contact_number="9000000002", address="Bangalore, India", medical_history="None"),
            Patient(name="Vijay Sethupathi", age=45, gender="Male", contact_number="9000000003", address="Madurai, India", medical_history="Diabetes"),
            Patient(name="Ananya Pandey", age=24, gender="Female", contact_number="9000000004", address="Mumbai, India", medical_history="Asthma"),
        ]
        for p in patients: db.session.add(p)
        db.session.commit() # Commit to get IDs

        # Seeding Initial Notifications for testing the new system
        admin_id = User.query.filter_by(role='administrator').first().id
        notifs = [
            Notification(user_id=admin_id, title="System Upgraded", message="The notification system has been optimized.", type="info"),
            Notification(user_id=admin_id, title="Stock Alert", message="Check Pharmacy for low stock items.", type="warning")
        ]
        for n in notifs: db.session.add(n)

        print("Seeding Pharmacy Inventory...")
        drugs = [
            Pharmacy(drug_name="Paracetamol 500mg", quantity_in_stock=500, price=5.50),
            Pharmacy(drug_name="Amoxicillin 250mg", quantity_in_stock=200, price=12.00),
            Pharmacy(drug_name="Metformin 500mg", quantity_in_stock=300, price=8.75),
            Pharmacy(drug_name="Atorvastatin 10mg", quantity_in_stock=150, price=25.00),
            Pharmacy(drug_name="Lisinopril 5mg", quantity_in_stock=100, price=18.50),
        ]
        for drug in drugs: db.session.add(drug)

        print("Seeding Staff...")
        staff_members = [
            Staff(name="Kiran Bedi", role="Nurse", contact_number="8888888881", shift="Morning"),
            Staff(name="Vikram Rathore", role="Receptionist", contact_number="8888888882", shift="Evening"),
            Staff(name="Meena Kumari", role="Pharmacist", contact_number="8888888883", shift="Night"),
        ]
        for s in staff_members: db.session.add(s)

        print("Seeding Appointments...")
        appointments = [
            Appointment(patient_id=1, doctor_id=1, appointment_date=datetime.now() + timedelta(days=1), status="Scheduled", notes="Routine checkup"),
            Appointment(patient_id=2, doctor_id=2, appointment_date=datetime.now() + timedelta(days=2), status="Scheduled", notes="Pediatric consultation"),
            Appointment(patient_id=3, doctor_id=3, appointment_date=datetime.now() - timedelta(days=1), status="Completed", notes="Knee pain follow-up"),
        ]
        for a in appointments: db.session.add(a)

        print("Seeding Lab Tests...")
        labs = [
            Laboratory(patient_id=1, doctor_id=1, test_name="Blood Sugar (Fasting)", price=150.0, status="Completed", result="110 mg/dL", is_billed=True),
            Laboratory(patient_id=1, doctor_id=1, test_name="Lipid Profile", price=450.0, status="Pending", is_billed=False),
            Laboratory(patient_id=3, doctor_id=3, test_name="X-Ray Knee (AP/LAT)", price=800.0, status="Completed", result="Minor fracture detected", is_billed=False),
        ]
        for l in labs: db.session.add(l)

        print("Seeding Ward Admissions...")
        wards = [
            Ward(patient_id=3, bed_number="A-101", daily_rate=1200.0, status="Occupied", is_billed=False),
            Ward(patient_id=1, bed_number="B-205", daily_rate=2500.0, admission_date=datetime.now() - timedelta(days=5), discharge_date=datetime.now() - timedelta(days=2), status="Discharged", is_billed=True),
        ]
        for w in wards: db.session.add(w)

        print("Seeding Initial Bills...")
        bills = [
            Billing(patient_id=1, invoice_no="INV-PRESEED01", amount=1500.0, status="Paid", description="General Consultation Fee: ₹200.0\nLab Test: Blood Sugar - ₹150.0\nWard Stay: Bed B-205 (3 days) - ₹7500.0", date_issued=datetime.now() - timedelta(days=2)),
            Billing(patient_id=2, invoice_no="INV-PRESEED02", amount=200.0, status="Unpaid", description="General Consultation Fee: ₹200.0"),
        ]
        for b in bills: db.session.add(b)

        db.session.commit()
        print("\n" + "="*30)
        print("Dataset reverted to previous state!")
        print("="*30)

if __name__ == '__main__':
    seed_data()
