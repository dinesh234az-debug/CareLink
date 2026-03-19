from app import create_app
from models import Patient, Appointment, Billing, Ward, Laboratory, Prescription, Pharmacy, Doctor
from extensions import db
from sqlalchemy import func, case
import json
from datetime import datetime, timedelta

app = create_app()
with app.app_context():
    # 1. Patient Demographics (Gender)
    demographics_data = db.session.query(Patient.gender, func.count(Patient.id)).group_by(Patient.gender).all()
    demo_labels = [str(d[0]) for d in demographics_data]
    demo_values = [int(d[1]) for d in demographics_data]
    print(f"DEMO: labels={demo_labels}, values={demo_values}")

    # 2. Appointments Status
    app_status_data = db.session.query(Appointment.status, func.count(Appointment.id)).group_by(Appointment.status).all()
    app_labels = [str(a[0]) for a in app_status_data]
    app_values = [int(a[1]) for a in app_status_data]
    print(f"APP: labels={app_labels}, values={app_values}")

    # 3. Billing Revenue
    billing_data = db.session.query(Billing.status, func.sum(Billing.amount)).group_by(Billing.status).all()
    bill_labels = [str(b[0]) for b in billing_data]
    bill_values = [float(b[1]) if b[1] is not None else 0.0 for b in billing_data]
    print(f"BILL: labels={bill_labels}, values={bill_values}")

    # 4. Ward Occupancy
    ward_data = db.session.query(Ward.status, func.count(Ward.id)).group_by(Ward.status).all()
    ward_labels = [str(w[0]) for w in ward_data]
    ward_values = [int(w[1]) for w in ward_data]
    print(f"WARD: labels={ward_labels}, values={ward_values}")
    
    # 5. Pharmacy Usage
    pharmacy_data = db.session.query(Pharmacy.drug_name, func.sum(Prescription.quantity)).join(Prescription).group_by(Pharmacy.drug_name).all()
    pharm_labels = [str(p[0]) for p in pharmacy_data]
    pharm_values = [int(p[1]) if p[1] is not None else 0 for p in pharmacy_data]
    print(f"PHARM: labels={pharm_labels}, values={pharm_values}")

    # 6. Laboratory Test Status
    lab_status_data = db.session.query(Laboratory.status, func.count(Laboratory.id)).group_by(Laboratory.status).all()
    lab_labels = [str(l[0]) for l in lab_status_data]
    lab_values = [int(l[1]) for l in lab_status_data]
    print(f"LAB: labels={lab_labels}, values={lab_values}")

    # 7. Revenue Trends (Last 7 Days)
    seven_days_ago = datetime.now() - timedelta(days=7)
    revenue_trend_data = db.session.query(
        func.date(Billing.date_issued).label('date'),
        func.sum(Billing.amount).label('total')
    ).filter(Billing.date_issued >= seven_days_ago).group_by(func.date(Billing.date_issued)).order_by('date').all()
    rev_trend_labels = [str(r.date) for r in revenue_trend_data]
    rev_trend_values = [float(r.total) for r in revenue_trend_data]
    print(f"REV TREND: labels={rev_trend_labels}, values={rev_trend_values}")

    # 8. Age Distribution
    age_data = db.session.query(
        case(
            (Patient.age < 18, '0-17'),
            (Patient.age < 35, '18-34'),
            (Patient.age < 55, '35-54'),
            else_='55+'
        ).label('age_group'),
        func.count(Patient.id)
    ).group_by('age_group').all()
    age_labels = [str(a[0]) for a in age_data]
    age_values = [int(a[1]) for a in age_data]
    print(f"AGE DIST: labels={age_labels}, values={age_values}")

    # 9. Doctor Specialization
    spec_data = db.session.query(Doctor.specialization, func.count(Doctor.id)).group_by(Doctor.specialization).all()
    spec_labels = [str(s[0]) for s in spec_data]
    spec_values = [int(s[1]) for s in spec_data]
    print(f"SPEC DIST: labels={spec_labels}, values={spec_values}")

    # 10. Appointment Trends (Last 7 Days)
    appt_trend_data = db.session.query(
        func.date(Appointment.appointment_date).label('date'),
        func.count(Appointment.id).label('count')
    ).filter(Appointment.appointment_date >= seven_days_ago).group_by(func.date(Appointment.appointment_date)).order_by('date').all()
    appt_trend_labels = [str(a.date) for a in appt_trend_data]
    appt_trend_values = [int(a.count) for a in appt_trend_data]
    print(f"APP TREND: labels={appt_trend_labels}, values={appt_trend_values}")
