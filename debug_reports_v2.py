try:
    from app import create_app
    from models import Patient, Appointment, Billing, Ward
    from sqlalchemy import func
    from extensions import db
    import json

    app = create_app()
    with app.app_context():
        # 1. Patient Demographics (Gender)
        demographics_data = db.session.query(Patient.gender, func.count(Patient.id)).group_by(Patient.gender).all()
        print("--- Demographics ---")
        for d in demographics_data:
            print(f"Gender: {d[0]}, Count: {d[1]}")

        # 2. Appointments Status
        app_status_data = db.session.query(Appointment.status, func.count(Appointment.id)).group_by(Appointment.status).all()
        print("\n--- Appointments ---")
        for a in app_status_data:
            print(f"Status: {a[0]}, Count: {a[1]}")

        # 3. Billing Revenue (Paid vs Unpaid totals)
        billing_data = db.session.query(Billing.status, func.sum(Billing.amount)).group_by(Billing.status).all()
        print("\n--- Billing ---")
        for b in billing_data:
            print(f"Status: {b[0]}, Total: {b[1]}")

        # 4. Ward Occupancy (Admitted vs Discharged)
        ward_data = db.session.query(Ward.status, func.count(Ward.id)).group_by(Ward.status).all()
        print("\n--- Ward ---")
        for w in ward_data:
            print(f"Status: {w[0]}, Count: {w[1]}")
except Exception as e:
    import traceback
    print("ERROR occurred:")
    traceback.print_exc()
