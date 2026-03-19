from app import create_app
from models import Patient, ClinicalRecord, Allergy, ChronicCondition, Doctor
from extensions import db

app = create_app()
with app.app_context():
    print("Seeding sample EHR data...")
    
    # Get a patient and a doctor
    patient = Patient.query.first()
    doctor = Doctor.query.first()
    
    if patient and doctor:
        # Add a Clinical Record
        rec1 = ClinicalRecord(
            patient_id=patient.id,
            doctor_id=doctor.id,
            diagnosis="Seasonal Allergies",
            notes="Patient reports frequent sneezing and watery eyes during spring. Prescribed antihistamines.",
            treatment="Cetirizine 10mg daily"
        )
        db.session.add(rec1)
        
        # Add an Allergy
        all1 = Allergy(
            patient_id=patient.id,
            allergy_name="Pollens",
            severity="Moderate",
            notes="Seasonal spikes"
        )
        db.session.add(all1)
        
        # Add a Chronic Condition
        cond1 = ChronicCondition(
            patient_id=patient.id,
            condition_name="Mild Asthma",
            status="Managed",
            notes="Diagnosed in childhood"
        )
        db.session.add(cond1)
        
        db.session.commit()
        print(f"Sample data added for {patient.name}")
    else:
        print("Required entities not found for seeding.")
