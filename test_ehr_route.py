
from app import create_app
from models import Patient, Doctor, ClinicalRecord, Appointment, Laboratory, Ward, Prescription, Pharmacy
from flask import url_for
from datetime import datetime

app = create_app()
with app.app_context():
    patient_id = 1
    print(f"Testing EHR Detail for Patient ID: {patient_id}")
    try:
        patient = Patient.query.get(patient_id)
        if not patient:
            print("Patient not found.")
        else:
            print(f"Patient Name: {patient.name}")
            
            timeline = []
            # Appointments
            print("Checking appointments...")
            for a in patient.appointments:
                doc_name = a.doctor.name if a.doctor else "Unknown"
                timeline.append({'type': 'appointment', 'date': a.appointment_date})
            
            # Lab Tests
            print("Checking lab tests...")
            for l in patient.lab_tests:
                timeline.append({'type': 'lab', 'date': l.date_requested})
                
            # Clinical Records
            print("Checking clinical records...")
            for c in patient.clinical_records:
                timeline.append({'type': 'clinical', 'date': c.created_at})
                
            # Ward admissions
            print("Checking ward admissions...")
            for w in patient.ward_admissions:
                timeline.append({'type': 'ward', 'date': w.admission_date})
                
            # Prescriptions
            print("Checking prescriptions...")
            for p in patient.prescriptions:
                timeline.append({'type': 'pharmacy', 'date': p.date_dispensed})
            
            print(f"Timeline items: {len(timeline)}")
            print("Sorting timeline...")
            try:
                timeline.sort(key=lambda x: x['date'] or datetime.min, reverse=True)
                print("Sort successful.")
            except Exception as e:
                print(f"Sort failed: {e}")
                
            print("EHR Test Completed Successfully.")
    except Exception as e:
        import traceback
        print(f"ERROR: {e}")
        traceback.print_exc()
