from app import app
from models import Appointment
from datetime import datetime

with app.app_context():
    # Attempt to trigger the update logic if possible, or just check
    # Since my routes call it, I'll just check the DB state
    appts = Appointment.query.all()
    print("--- Appointment Status ---")
    for a in appts:
        print(f"ID: {a.id}, Date: {a.appointment_date}, Status: {a.status}, Now: {datetime.now()}")
    
    # Manually run the update logic to see if it works as intended when triggered
    expired = Appointment.query.filter(
        Appointment.status == 'Scheduled',
        Appointment.appointment_date < datetime.now()
    ).all()
    print(f"\nFound {len(expired)} expired appointments.")
    for appt in expired:
        print(f"Updating ID {appt.id} to Completed")
        appt.status = 'Completed'
    
    from extensions import db
    db.session.commit()
    print("\nUpdate complete.")
