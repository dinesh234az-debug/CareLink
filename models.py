from extensions import db
from flask_login import UserMixin

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)
    role = db.Column(db.String(50), nullable=False) # administrator, doctor, nurse, receptionist, pharmacist, patient
    reliability_score = db.Column(db.Float, default=5.0) # 0.0 to 5.0

    def has_role(self, *roles):
        if self.role == 'administrator':
            return True
        return self.role in roles

    # Relationship to Patient if this is a patient user
    patient_profile = db.relationship('Patient', backref='user', uselist=False)

class Patient(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), unique=True, nullable=True) # Optional for now to avoid breaking existing data
    email = db.Column(db.String(150), unique=True, nullable=True) # Optional for now to avoid breaking existing data
    name = db.Column(db.String(200), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    gender = db.Column(db.String(20), nullable=False)
    contact_number = db.Column(db.String(20), nullable=False)
    address = db.Column(db.Text, nullable=True)
    medical_history = db.Column(db.Text, nullable=True)
    current_status = db.Column(db.String(50), default='Outpatient') # Outpatient, Inpatient, Discharged
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())

    # Relationships
    vitals = db.relationship('Vitals', backref='patient', lazy=True)
    clinical_records = db.relationship('ClinicalRecord', backref='patient', lazy=True)
    allergies = db.relationship('Allergy', backref='patient', lazy=True)
    conditions = db.relationship('ChronicCondition', backref='patient', lazy=True)

class Doctor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), unique=True, nullable=True) # Linked User account
    name = db.Column(db.String(200), nullable=False)
    specialization = db.Column(db.String(100), nullable=False)
    contact_number = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(150), nullable=False)
    available_days = db.Column(db.String(200), nullable=False)
    signature_data = db.Column(db.Text, nullable=True) # Base64 encoded signature
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())

    # Relationship to User for easier access
    user = db.relationship('User', backref=db.backref('doctor_profile', uselist=False))

class Staff(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=True) # Added email field
    role = db.Column(db.String(50), nullable=False)
    contact_number = db.Column(db.String(20), nullable=False)
    shift = db.Column(db.String(50), nullable=False)
    ward = db.Column(db.String(50), nullable=True) # Added ward for nurses
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())

class Appointment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctor.id'), nullable=False)
    appointment_date = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(50), default='Scheduled')
    notes = db.Column(db.Text, nullable=True)
    vitals_id = db.Column(db.Integer, db.ForeignKey('vitals.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    
    patient = db.relationship('Patient', backref=db.backref('appointments', lazy=True))
    doctor = db.relationship('Doctor', backref=db.backref('appointments', lazy=True))
    vitals_snapshot = db.relationship('Vitals', foreign_keys=[vitals_id])

class Billing(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'), nullable=False)
    invoice_no = db.Column(db.String(50), unique=True, nullable=True)
    amount = db.Column(db.Float, nullable=False)
    date_issued = db.Column(db.DateTime, default=db.func.current_timestamp())
    status = db.Column(db.String(50), default='Unpaid')
    description = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    
    patient = db.relationship('Patient', backref=db.backref('bills', lazy=True))

class Laboratory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctor.id'), nullable=False)
    test_name = db.Column(db.String(200), nullable=False)
    price = db.Column(db.Float, default=0.0)
    is_billed = db.Column(db.Boolean, default=False)
    date_requested = db.Column(db.DateTime, default=db.func.current_timestamp())
    status = db.Column(db.String(50), default='Pending')
    result = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    
    patient = db.relationship('Patient', backref=db.backref('lab_tests', lazy=True))
    doctor = db.relationship('Doctor', backref=db.backref('lab_tests', lazy=True))

class Ward(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'), nullable=False)
    bed_number = db.Column(db.String(50), nullable=False)
    daily_rate = db.Column(db.Float, default=500.0)
    is_billed = db.Column(db.Boolean, default=False)
    admission_date = db.Column(db.DateTime, default=db.func.current_timestamp())
    discharge_date = db.Column(db.DateTime, nullable=True)
    status = db.Column(db.String(50), default='Occupied') # Occupied, Discharged
    nursing_notes = db.Column(db.Text, nullable=True)
    treatment_plan = db.Column(db.Text, nullable=True)
    discharge_summary = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    
    patient = db.relationship('Patient', backref=db.backref('ward_admissions', lazy=True))

class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    title = db.Column(db.String(100), nullable=False)
    message = db.Column(db.String(255), nullable=False)
    type = db.Column(db.String(50), default='info') # info, success, warning, danger
    link = db.Column(db.String(100), nullable=True)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())

class Pharmacy(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    drug_name = db.Column(db.String(200), nullable=False)
    quantity_in_stock = db.Column(db.Integer, nullable=False, default=0)
    price = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())

class Prescription(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'), nullable=False)
    drug_id = db.Column(db.Integer, db.ForeignKey('pharmacy.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    price_at_dispensing = db.Column(db.Float, nullable=False)
    is_billed = db.Column(db.Boolean, default=False)
    date_dispensed = db.Column(db.DateTime, default=db.func.current_timestamp())
    
    patient = db.relationship('Patient', backref=db.backref('prescriptions', lazy=True))
    drug = db.relationship('Pharmacy', backref=db.backref('dispensed_items', lazy=True))

class Vitals(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'), nullable=False)
    recorded_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    temperature = db.Column(db.String(20), nullable=True) # e.g., 98.6 F
    blood_pressure = db.Column(db.String(20), nullable=True) # e.g., 120/80
    pulse_rate = db.Column(db.String(20), nullable=True)
    respiratory_rate = db.Column(db.String(20), nullable=True)
    oxygen_saturation = db.Column(db.String(20), nullable=True)
    weight = db.Column(db.String(20), nullable=True)
    height = db.Column(db.String(20), nullable=True)
    recorded_at = db.Column(db.DateTime, default=db.func.current_timestamp())

class ClinicalRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctor.id'), nullable=False)
    diagnosis = db.Column(db.String(255), nullable=True)
    notes = db.Column(db.Text, nullable=False)
    treatment = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    
    doctor = db.relationship('Doctor', backref=db.backref('clinical_records', lazy=True))

class Allergy(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'), nullable=False)
    allergy_name = db.Column(db.String(150), nullable=False)
    severity = db.Column(db.String(50), default='Moderate') # Mild, Moderate, Severe
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())

class ChronicCondition(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'), nullable=False)
    condition_name = db.Column(db.String(150), nullable=False)
    status = db.Column(db.String(50), default='Active') # Active, Under Control, Remission
    on_set_date = db.Column(db.Date, nullable=True)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())

class Shift(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    shift_date = db.Column(db.Date, nullable=False)
    shift_type = db.Column(db.String(50), nullable=False) # Morning, Evening, Night
    status = db.Column(db.String(50), default='Assigned') # Assigned, Posted (Marketplace), Claimed (Pending), Approved (Done)
    claimed_by_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())

    user = db.relationship('User', foreign_keys=[user_id], backref=db.backref('shifts', lazy=True))
    claimed_by = db.relationship('User', foreign_keys=[claimed_by_id])

    @property
    def is_urgent(self):
        from datetime import datetime, timedelta
        if not self.shift_date:
            return False
        # Urgent if shift is within the next 24 hours
        diff = datetime.combine(self.shift_date, datetime.min.time()) - datetime.now()
        return diff.days == 0 or (diff.days == 1 and diff.seconds < 3600 * 24)
