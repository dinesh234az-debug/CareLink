from app import create_app
from models import Patient, Appointment, Billing, Ward, Laboratory, Prescription, Pharmacy, Doctor
from extensions import db
from sqlalchemy import func
import json
from datetime import datetime, timedelta

app = create_app()
with app.app_context():
    print("Testing Reports Logic...")
    seven_days_ago = datetime.now() - timedelta(days=7)
    
    try:
        # 1. Appointment Trends
        print("Fetching Appointment Trends...")
        appt_trend_data = db.session.query(
            func.date(Appointment.appointment_date).label('date'),
            func.count(Appointment.id).label('count')
        ).filter(Appointment.appointment_date >= seven_days_ago).group_by(func.date(Appointment.appointment_date)).order_by('date').all()
        print(f"Appts: {len(appt_trend_data)}")

        # 2. Revenue Trends
        print("Fetching Revenue Trends...")
        revenue_trend_data = db.session.query(
            func.date(Billing.date_issued).label('date'),
            func.sum(Billing.amount).label('total')
        ).filter(Billing.date_issued >= seven_days_ago).group_by(func.date(Billing.date_issued)).order_by('date').all()
        print(f"Revenue: {len(revenue_trend_data)}")

        # 3. Payment Status
        print("Fetching Payment Status...")
        payment_data = db.session.query(Billing.status, func.count(Billing.id)).group_by(Billing.status).all()
        print(f"Payment: {len(payment_data)}")

        # 4. Medicine Stock
        print("Fetching Medicine Stock...")
        pharmacy_data = Pharmacy.query.all()
        print(f"Pharmacy: {len(pharmacy_data)}")
        
        print("Logic Success!")
    except Exception as e:
        import traceback
        print(f"LOGIC ERROR: {e}")
        traceback.print_exc()
