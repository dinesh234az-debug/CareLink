from app import create_app
from models import Patient, Appointment, Billing, Laboratory, Ward, Pharmacy, Notification, Prescription, Vitals
from extensions import db
from datetime import datetime

def safe_parse(date_val):
    if not date_val:
        return datetime.now()
    if isinstance(date_val, datetime):
        return date_val
    for fmt in ('%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M:%S.%f', '%Y-%m-%d'):
        try:
            return datetime.strptime(date_val, fmt)
        except:
            continue
    return datetime.now()

app = create_app()
with app.app_context():
    # List of models to check and their date fields
    models_to_check = [
        (Patient, ['created_at']),
        (Appointment, ['appointment_date', 'created_at']),
        (Billing, ['date_issued', 'created_at']),
        (Laboratory, ['date_requested', 'created_at']),
        (Ward, ['admission_date', 'discharge_date', 'created_at']),
        (Pharmacy, ['created_at']),
        (Notification, ['created_at']),
        (Prescription, ['date_dispensed', 'created_at']),
        (Vitals, ['recorded_at', 'created_at'])
    ]

    for model, fields in models_to_check:
        print(f"Checking model: {model.__name__}")
        items = model.query.all()
        for item in items:
            changed = False
            for field in fields:
                val = getattr(item, field)
                if val and isinstance(val, str):
                    new_val = safe_parse(val)
                    setattr(item, field, new_val)
                    changed = True
                    print(f"  Fixed {field} for {model.__name__} ID {item.id}: {val} -> {new_val}")
            
            if not getattr(item, 'created_at', None):
                # If created_at is missing (some might be due to migration issues)
                try:
                    setattr(item, 'created_at', datetime.now())
                    changed = True
                except:
                    pass
        
        try:
            db.session.commit()
            print(f"  Committed changes for {model.__name__}")
        except Exception as e:
            db.session.rollback()
            print(f"  Error committing {model.__name__}: {e}")

    print("Database date normalization complete.")
