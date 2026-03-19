try:
    from app import create_app
    from models import Patient, Appointment, Billing, Ward
    from sqlalchemy import func
    from extensions import db
    import json

    app = create_app()
    with app.app_context():
        print("START_DATA")
        
        # 1. Patient Demographics (Gender)
        demographics_data = db.session.query(Patient.gender, func.count(Patient.id)).group_by(Patient.gender).all()
        print(f"DEMO_LABELS: {[str(d[0]) for d in demographics_data]}")
        print(f"DEMO_VALUES: {[int(d[1]) for d in demographics_data]}")

        # 2. Appointments Status
        app_status_data = db.session.query(Appointment.status, func.count(Appointment.id)).group_by(Appointment.status).all()
        print(f"APP_LABELS: {[str(a[0]) for a in app_status_data]}")
        print(f"APP_VALUES: {[int(a[1]) for a in app_status_data]}")

        # 3. Billing Revenue (Paid vs Unpaid totals)
        billing_data = db.session.query(Billing.status, func.sum(Billing.amount)).group_by(Billing.status).all()
        print(f"BILL_LABELS: {[str(b[0]) for b in billing_data]}")
        print(f"BILL_VALUES: {[float(b[1]) if b[1] is not None else 0.0 for b in billing_data]}")

        # 4. Ward Occupancy (Admitted vs Discharged)
        ward_data = db.session.query(Ward.status, func.count(Ward.id)).group_by(Ward.status).all()
        print(f"WARD_LABELS: {[str(w[0]) for w in ward_data]}")
        print(f"WARD_VALUES: {[int(w[1]) for w in ward_data]}")
        
        print("END_DATA")
except Exception as e:
    import traceback
    print("ERROR occurred:")
    traceback.print_exc()
