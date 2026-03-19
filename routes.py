from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from models import User, Patient, Doctor, Staff, Appointment, Billing, Laboratory, Ward, Pharmacy, Notification, Prescription, Vitals, ClinicalRecord, Allergy, ChronicCondition
from extensions import db, bcrypt
from auth import role_required
from datetime import datetime
import traceback
import os

def register_routes(app):
    def update_expired_appointments():
        from models import Appointment
        from extensions import db
        from datetime import datetime
        
        print(f"DEBUG: update_expired_appointments running at {datetime.now()}")
        expired = Appointment.query.filter(
            Appointment.status == 'Scheduled',
            Appointment.appointment_date < datetime.now()
        ).all()
        print(f"DEBUG: Found {len(expired)} expired appointments")
        
        if expired:
            for appt in expired:
                print(f"DEBUG: Updating Appointment {appt.id} to Completed")
                appt.status = 'Completed'
            try:
                db.session.commit()
                print("DEBUG: Commit successful")
            except Exception as e:
                db.session.rollback()
                print(f"DEBUG: Error auto-updating appointments: {e}")

    print("DEBUG: Registering Prescription Printing Routes...")
    @app.route('/prescription/print/<int:record_id>', endpoint='print_prescription')
    @login_required
    def print_prescription_view(record_id):
        from models import ClinicalRecord
        print(f"DEBUG: print_prescription_view called for record {record_id}")
        record = ClinicalRecord.query.get_or_404(record_id)
        if current_user.role == 'patient':
            if not current_user.patient_profile or current_user.patient_profile.id != record.patient_id:
                flash('Access denied.', 'danger')
                return redirect(url_for('dashboard'))
        elif current_user.role not in ['doctor', 'administrator', 'nurse']:
             flash('Access denied.', 'danger')
             return redirect(url_for('dashboard'))
        
        return render_template('prescription_print.html', record=record)

    @app.route('/doctor/signature', methods=['POST'], endpoint='save_signature')
    @login_required
    @role_required('doctor', 'administrator')
    def save_signature_view():
        from models import Doctor
        print("DEBUG: save_signature_view called")
        doctor = current_user.doctor_profile
        if not doctor:
            doctor_id = request.form.get('doctor_id')
            if doctor_id:
                doctor = Doctor.query.get(doctor_id)
        
        if not doctor:
            flash('Doctor profile not found.', 'danger')
            return redirect(url_for('dashboard'))
        
        signature_data = request.form.get('signature_data')
        if signature_data:
            print(f"DEBUG: Saving signature data for doctor {doctor.id}")
            doctor.signature_data = signature_data
            db.session.commit()
            flash('Signature saved successfully.', 'success')
        return redirect(request.referrer or url_for('dashboard'))

    print("DEBUG: Prescription Printing Routes Registered.")

    @app.errorhandler(403)
    def forbidden(e):
        return render_template('403.html'), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template('404.html'), 404


    @app.route('/')
    def index():
        if current_user.is_authenticated:
            return redirect(url_for('dashboard'))
        return redirect(url_for('login'))

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for('dashboard'))
            
        if request.method == 'POST':
            email = request.form.get('email', '').strip().lower()
            password = request.form.get('password')
            print(f"DEBUG LOGIN Attempt: Email={email}, PasswordLength={len(password) if password else 0}")
            
            user = User.query.filter(db.func.lower(User.email) == email).first()
            if user:
                print(f"DEBUG LOGIN: User found in DB. Role={user.role}")
                if bcrypt.check_password_hash(user.password, password):
                    print("DEBUG LOGIN: Bcrypt hash match! Logging in...")
                    login_user(user)
                    flash('Logged in successfully.', 'success')
                    return redirect(url_for('dashboard'))
                else:
                    print("DEBUG LOGIN: Bcrypt hash mismatch!")
            else:
                print("DEBUG LOGIN: User not found in database.")
            
            flash('Invalid email or password.', 'danger')
                
        return render_template('login.html')

    @app.route('/logout')
    @login_required
    def logout():
        logout_user()
        flash('You have been logged out.', 'info')
        return redirect(url_for('login'))

    @app.route('/settings')
    @login_required
    def settings():
        return render_template('settings.html', section_title='Settings')

    @app.route('/dashboard')
    @login_required
    def dashboard():
        try:
            update_expired_appointments()
            from models import Patient, Doctor, Appointment, Laboratory, Ward, Pharmacy, Billing, Prescription
            from datetime import datetime
            
            # General Stats
            active_patients = Patient.query.count()
            total_doctors = Doctor.query.count()
            
            # Smart "Doctors On Duty" calculation based on today's schedule
            import re
            today_weekday = datetime.now().strftime('%a') # e.g., 'Mon', 'Tue'
            all_doctors = Doctor.query.all()
            doctors_on_duty = 0
            
            days_map = {'Mon': 0, 'Tue': 1, 'Wed': 2, 'Thu': 3, 'Fri': 4, 'Sat': 5, 'Sun': 6}
            today_idx = days_map.get(today_weekday)
            
            for dr in all_doctors:
                if not dr.available_days:
                    continue
                
                # Check for simple inclusion (e.g., "Mon, Wed, Fri")
                if today_weekday in dr.available_days:
                    doctors_on_duty += 1
                    continue
                
                # Check for ranges (e.g., "Mon–Fri" or "Mon-Fri")
                range_matches = re.findall(r'(\w{3})[–-](\w{3})', dr.available_days)
                found = False
                for start_day, end_day in range_matches:
                    if start_day in days_map and end_day in days_map:
                        start_idx = days_map[start_day]
                        end_idx = days_map[end_day]
                        if start_idx <= end_idx:
                            if start_idx <= today_idx <= end_idx:
                                found = True
                                break
                        else: # Wrap around
                            if today_idx >= start_idx or today_idx <= end_idx:
                                found = True
                                break
                if found:
                    doctors_on_duty += 1
            
            appointments_today = Appointment.query.filter(db.func.strftime('%Y-%m-%d', Appointment.appointment_date) == datetime.now().strftime('%Y-%m-%d'), Appointment.status == 'Scheduled').count()
            pending_labs = Laboratory.query.filter_by(status='Pending').count()
            
            # Role-Specific Data
            role_data = {}
            if current_user.role == 'doctor':
                doctor = Doctor.query.filter_by(email=current_user.email).first()
                if doctor:
                    role_data['my_appointments'] = Appointment.query.filter_by(doctor_id=doctor.id, status='Scheduled').all()
                    role_data['my_lab_requests'] = Laboratory.query.filter_by(doctor_id=doctor.id, status='Pending').all()
            
            elif current_user.role == 'pharmacist':
                role_data['low_stock'] = Pharmacy.query.filter(Pharmacy.quantity_in_stock < 50).all()
                role_data['recent_prescriptions'] = Prescription.query.order_by(Prescription.date_dispensed.desc()).limit(5).all()
                
            elif current_user.role == 'patient':
                patient = current_user.patient_profile
                if patient:
                    role_data['my_appointments'] = Appointment.query.filter_by(patient_id=patient.id).all()
                    role_data['my_bills'] = Billing.query.filter_by(patient_id=patient.id).all()
                    role_data['my_labs'] = Laboratory.query.filter_by(patient_id=patient.id).all()
            
            elif current_user.role == 'nurse':
                role_data['occupied_beds'] = Ward.query.filter_by(status='Occupied').count()
                role_data['recent_admissions'] = Ward.query.order_by(Ward.admission_date.desc()).limit(5).all()

            elif current_user.role == 'receptionist':
                role_data['pending_bills'] = Billing.query.filter_by(status='Unpaid').all()

            # Recent Activity Feed (Global for Admin/Receptionist, can be filtered otherwise)
            # Filter for TODAY'S information only - robust string comparison
            today_str = datetime.now().strftime('%Y-%m-%d')
            
            recent_patients = Patient.query.filter(db.func.strftime('%Y-%m-%d', Patient.created_at) == today_str).order_by(Patient.created_at.desc()).all()
            recent_appointments = Appointment.query.filter(db.func.strftime('%Y-%m-%d', Appointment.created_at) == today_str).order_by(Appointment.created_at.desc()).all()
            recent_labs = Laboratory.query.filter(db.func.strftime('%Y-%m-%d', Laboratory.created_at) == today_str).order_by(Laboratory.created_at.desc()).all()
            recent_wards = Ward.query.filter(db.func.strftime('%Y-%m-%d', Ward.created_at) == today_str).order_by(Ward.created_at.desc()).all()

            def safe_date(date_val):
                if isinstance(date_val, str):
                    try:
                        return datetime.strptime(date_val, '%Y-%m-%d %H:%M:%S')
                    except:
                        try:
                            return datetime.strptime(date_val, '%Y-%m-%d %H:%M:%S.%f')
                        except:
                            return datetime.min
                return date_val or datetime.min

            activities = []
            for p in recent_patients:
                activities.append({'icon': 'fa-user-plus', 'bg': 'bg-blue', 'title': 'New Patient Registered', 'description': f"{p.name}", 'time': safe_date(p.created_at), 'author': 'System'})
            for a in recent_appointments:
                activities.append({'icon': 'fa-calendar-check', 'bg': 'bg-green', 'title': 'Appointment Scheduled', 'description': f"For Patient #{a.patient_id}", 'time': safe_date(a.created_at), 'author': 'System'})
            for l in recent_labs:
                activities.append({'icon': 'fa-flask-vial', 'bg': 'bg-purple', 'title': 'Lab Test Requested', 'description': f"{l.test_name} for Patient #{l.patient_id}", 'time': safe_date(l.created_at), 'author': 'System'})
            for w in recent_wards:
                activities.append({'icon': 'fa-bed', 'bg': 'bg-orange', 'title': 'Ward Admission', 'description': f"Bed {w.bed_number} for Patient #{w.patient_id}", 'time': safe_date(w.created_at), 'author': 'System'})
                
            activities.sort(key=lambda x: x['time'], reverse=True)
            recent_activity = activities[:5]
            
            return render_template('dashboard.html', 
                                 active_patients=active_patients,
                                 total_doctors=total_doctors,
                                 doctors_on_duty=doctors_on_duty,
                                 appointments_today=appointments_today,
                                 pending_labs=pending_labs,
                                 recent_activity=recent_activity,
                                 role_data=role_data)
        except Exception as e:
            print(f"DEBUG DASHBOARD ERROR: {e}")
            import traceback
            traceback.print_exc()
            return f"Internal Server Error: {str(e)}", 500


    @app.route('/patient', methods=['GET', 'POST'])
    @login_required
    @role_required('doctor', 'nurse', 'receptionist')
    def patient_section():
        if request.method == 'POST':
            # Handle new patient form submission
            name = request.form.get('name')
            age = request.form.get('age')
            gender = request.form.get('gender')
            contact_number = request.form.get('contact_number')
            address = request.form.get('address')
            medical_history = request.form.get('medical_history')
            
            # Login Credentials
            email = request.form.get('email')
            password = request.form.get('password')
            
            # Check if email already exists
            existing_user = User.query.filter_by(email=email).first()
            if existing_user:
                flash('Email already registered. Please use a different email.', 'danger')
                return redirect(url_for('patient_section'))

            try:
                # 1. Create User account
                hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
                new_user = User(
                    email=email,
                    password=hashed_password,
                    role='patient'
                )
                db.session.add(new_user)
                db.session.flush() # Get user ID before commit
                
                # 2. Create Patient profile
                new_patient = Patient(
                    user_id=new_user.id,
                    email=email,
                    name=name,
                    age=age,
                    gender=gender,
                    contact_number=contact_number,
                    address=address,
                    medical_history=medical_history
                )
                db.session.add(new_patient)
                db.session.commit()
                flash(f'Patient registered successfully! Login credentials created for {email}.', 'success')
            except Exception as e:
                db.session.rollback()
                flash(f'Error adding patient: {str(e)}', 'danger')
                
            return redirect(url_for('patient_section'))
            
        # GET request - fetch all patients
        patients = Patient.query.order_by(Patient.created_at.desc()).all()
        return render_template('patients.html', section_title='Patient Section', patients=patients)

    @app.route('/patient/edit/<int:id>', methods=['GET', 'POST'])
    @login_required
    @role_required('doctor', 'nurse', 'receptionist')
    def edit_patient(id):
        patient = Patient.query.get_or_404(id)
        if request.method == 'POST':
            patient.name = request.form.get('name')
            patient.age = request.form.get('age')
            patient.gender = request.form.get('gender')
            patient.contact_number = request.form.get('contact_number')
            patient.address = request.form.get('address')
            patient.medical_history = request.form.get('medical_history')
            try:
                db.session.commit()
                flash('Patient details updated successfully.', 'success')
                return redirect(url_for('patient_section'))
            except Exception as e:
                db.session.rollback()
                flash(f'Error updating patient: {str(e)}', 'danger')
        return render_template('edit_patient.html', patient=patient, section_title='Edit Patient')

    @app.route('/patient/delete/<int:id>', methods=['POST'])
    @login_required
    @role_required('doctor', 'receptionist', 'administrator')
    def delete_patient(id):
        patient = Patient.query.get_or_404(id)
        user_to_delete = User.query.get(patient.user_id) if patient.user_id else None
        try:
            db.session.delete(patient)
            if user_to_delete:
                db.session.delete(user_to_delete)
            db.session.commit()
            flash('Patient record and associated user account deleted.', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error deleting patient. They may have active associations (appointments/billing).', 'danger')
        return redirect(url_for('patient_section'))

    @app.route('/doctor', methods=['GET', 'POST'])
    @login_required
    @role_required('doctor', 'receptionist', 'administrator')
    def doctor_section():
        if request.method == 'POST':
            name = request.form.get('name')
            specialization = request.form.get('specialization')
            contact_number = request.form.get('contact_number')
            email = request.form.get('email', '').strip().lower()
            password = request.form.get('password') # Captured password
            available_days = request.form.get('available_days')
            
            try:
                # 1. Create User first
                hashed_pw = bcrypt.generate_password_hash(password).decode('utf-8')
                new_user = User(email=email, password=hashed_pw, role='doctor')
                db.session.add(new_user)
                db.session.flush() # Get user ID before commit

                # 2. Create Doctor linked to User
                new_doc = Doctor(
                    user_id=new_user.id,
                    name=name,
                    specialization=specialization,
                    contact_number=contact_number,
                    email=email,
                    available_days=available_days
                )
                db.session.add(new_doc)
                db.session.commit()
                flash(f'Doctor {name} and user account created successfully!', 'success')
            except Exception as e:
                db.session.rollback()
                flash(f'Error adding doctor: {str(e)}', 'danger')
            return redirect(url_for('doctor_section'))
            
        # GET request - fetch all doctors (ordered by ID/Chronological)
        doctors = Doctor.query.order_by(Doctor.id.asc()).all()
        return render_template('doctors.html', section_title='Doctor Section', doctors=doctors)

    @app.route('/doctor/edit/<int:id>', methods=['GET', 'POST'])
    @login_required
    @role_required('administrator')
    def edit_doctor(id):
        doctor = Doctor.query.get_or_404(id)
        if request.method == 'POST':
            doctor.name = request.form.get('name')
            doctor.specialization = request.form.get('specialization')
            doctor.contact_number = request.form.get('contact_number')
            doctor.email = request.form.get('email', '').strip().lower()
            doctor.available_days = request.form.get('available_days')
            
            # Always sync email to User record
            user = User.query.get(doctor.user_id)
            if user:
                user.email = doctor.email
            
            # Update password if provided
            new_password = request.form.get('password')
            if new_password:
                if user:
                    user.password = bcrypt.generate_password_hash(new_password).decode('utf-8')
                else:
                    # Fallback case: If user doesn't exist for some reason, create it
                    hashed_pw = bcrypt.generate_password_hash(new_password).decode('utf-8')
                    new_user = User(email=doctor.email, password=hashed_pw, role='doctor')
                    db.session.add(new_user)
                    db.session.flush()
                    doctor.user_id = new_user.id

            try:
                db.session.commit()
                flash('Doctor details updated successfully.', 'success')
                return redirect(url_for('doctor_section'))
            except Exception as e:
                db.session.rollback()
                flash(f'Error updating doctor: {str(e)}', 'danger')
        return render_template('edit_doctor.html', doctor=doctor, section_title='Edit Doctor')

    @app.route('/doctor/delete/<int:id>', methods=['POST'])
    @login_required
    @role_required('administrator')
    def delete_doctor(id):
        doctor = Doctor.query.get_or_404(id)
        try:
            db.session.delete(doctor)
            db.session.commit()
            flash('Doctor profile deleted.', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Cannot delete doctor due to existing associations.', 'danger')
        return redirect(url_for('doctor_section'))

    @app.route('/staff', methods=['GET', 'POST'])
    @login_required
    @role_required('administrator')
    def staff_section():
        if request.method == 'POST':
            name = request.form.get('name')
            email = request.form.get('email')
            ward = request.form.get('ward')
            role = request.form.get('role')
            if role != 'Nurse':
                ward = None
            if role == 'Admin':
                flash('Role "Admin" is not allowed for staff members.', 'danger')
                return redirect(url_for('staff_section'))
            contact_number = request.form.get('contact_number')
            shift = request.form.get('shift')
            
            new_staff = Staff(
                name=name,
                email=email,
                role=role,
                ward=ward,
                contact_number=contact_number,
                shift=shift
            )
            try:
                db.session.add(new_staff)
                db.session.commit()
                flash('Staff member added successfully!', 'success')
            except Exception as e:
                db.session.rollback()
                flash(f'Error adding staff: {str(e)}', 'danger')
            return redirect(url_for('staff_section'))
            
        staff_members = Staff.query.order_by(Staff.id.asc()).all()
        return render_template('staff.html', section_title='Staff Section', staff=staff_members)

    @app.route('/staff/edit/<int:id>', methods=['GET', 'POST'])
    @login_required
    @role_required('administrator')
    def edit_staff(id):
        staff_member = Staff.query.get_or_404(id)
        if request.method == 'POST':
            staff_member.name = request.form.get('name')
            staff_member.email = request.form.get('email')
            new_role = request.form.get('role')
            staff_member.ward = request.form.get('ward') if new_role == 'Nurse' else None
            if new_role == 'Admin':
                flash('Role "Admin" is not allowed for staff members.', 'danger')
                return redirect(url_for('staff_section'))
            staff_member.role = new_role
            staff_member.contact_number = request.form.get('contact_number')
            staff_member.shift = request.form.get('shift')
            try:
                db.session.commit()
                flash('Staff details updated successfully.', 'success')
                return redirect(url_for('staff_section'))
            except Exception as e:
                db.session.rollback()
                flash(f'Error updating staff: {str(e)}', 'danger')
        return render_template('edit_staff.html', staff=staff_member, section_title='Edit Staff')

    @app.route('/staff/delete/<int:id>', methods=['POST'])
    @login_required
    @role_required('administrator')
    def delete_staff(id):
        staff_member = Staff.query.get_or_404(id)
        try:
            db.session.delete(staff_member)
            db.session.commit()
            flash('Staff member deleted.', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error deleting staff member.', 'danger')
        return redirect(url_for('staff_section'))

    @app.route('/shifts', endpoint='shifts')
    @login_required
    @role_required('nurse', 'receptionist', 'pharmacist', 'doctor', 'administrator')
    def shifts_view():
        from models import Shift, User
        # Admins don't have personal shifts in the pool
        my_shifts = []
        if current_user.role != 'administrator':
            my_shifts = Shift.query.filter_by(user_id=current_user.id).order_by(Shift.shift_date.asc()).all()
        
        # Available shifts filtered by the user's role (catagorical isolation)
        if current_user.role == 'administrator':
            # Admins see all posted shifts in the marketplace? 
            # Or maybe just all shifts that don't belong to them?
            available_shifts = Shift.query.filter(
                Shift.status == 'Posted'
            ).order_by(Shift.shift_date.asc()).all()
        else:
            # Regular users only see shifts for their own role
            available_shifts = Shift.query.join(User, Shift.user_id == User.id).filter(
                Shift.status == 'Posted',
                Shift.user_id != current_user.id,
                User.role == current_user.role
            ).order_by(Shift.shift_date.asc()).all()
        
        pending_approvals = []
        if current_user.role == 'administrator':
            pending_approvals = Shift.query.filter_by(status='Claimed').all()
            
        return render_template('shifts.html', 
                               my_shifts=my_shifts, 
                               available_shifts=available_shifts,
                               pending_approvals=pending_approvals,
                               section_title='Shift Marketplace')

    @app.route('/shift/post/<int:shift_id>', methods=['POST'], endpoint='post_shift')
    @login_required
    @role_required('nurse', 'receptionist', 'pharmacist', 'doctor')
    def post_shift_view(shift_id):
        from models import Shift
        shift = Shift.query.get_or_404(shift_id)
        if shift.user_id != current_user.id:
            flash('Access denied.', 'danger')
            return redirect(url_for('shifts'))
        
        shift.status = 'Posted'
        db.session.commit()
        flash('Shift posted to marketplace.', 'success')
        return redirect(url_for('shifts'))

    @app.route('/shift/cancel/<int:shift_id>', methods=['POST'], endpoint='cancel_post')
    @login_required
    def cancel_post_view(shift_id):
        from models import Shift
        shift = Shift.query.get_or_404(shift_id)
        if shift.user_id != current_user.id:
            flash('Access denied.', 'danger')
            return redirect(url_for('shifts'))
        
        shift.status = 'Assigned'
        db.session.commit()
        flash('Marketplace post cancelled.', 'info')
        return redirect(url_for('shifts'))

    @app.route('/shift/claim/<int:shift_id>', methods=['POST'], endpoint='claim_shift')
    @login_required
    @role_required('nurse', 'receptionist', 'pharmacist', 'doctor')
    def claim_shift_view(shift_id):
        from models import Shift, Notification, User
        shift = Shift.query.get_or_404(shift_id)
        if shift.status != 'Posted' or shift.user_id == current_user.id:
            flash('This shift is no longer available.', 'warning')
            return redirect(url_for('shifts'))
        
        shift.status = 'Claimed'
        shift.claimed_by_id = current_user.id
        
        # Notify Admin
        admins = User.query.filter_by(role='administrator').all()
        for admin in admins:
            n = Notification(user_id=admin.id, title="Shift Swap Request", 
                             message=f"{current_user.email} wants to claim a shift from {shift.user.email}",
                             type="warning", link="shifts")
            db.session.add(n)
        
        db.session.commit()
        flash('Shift claim requested! Awaiting manager approval.', 'info')
        return redirect(url_for('shifts'))

    @app.route('/shift/approve/<int:shift_id>', methods=['POST'], endpoint='approve_swap')
    @login_required
    @role_required('administrator')
    def approve_swap_view(shift_id):
        from models import Shift, Notification
        shift = Shift.query.get_or_404(shift_id)
        if shift.status != 'Claimed':
            flash('Invalid status for approval.', 'danger')
            return redirect(url_for('shifts'))
        
        old_user = shift.user
        new_user = shift.claimed_by
        
        # Execute Swap
        shift.user_id = new_user.id
        shift.claimed_by_id = None
        shift.status = 'Assigned'
        
        # Notify both users
        n1 = Notification(user_id=old_user.id, title="Shift Swap Approved", 
                          message=f"Your shift on {shift.shift_date} has been swapped with {new_user.email}",
                          type="success", link="shifts")
        n2 = Notification(user_id=new_user.id, title="Shift Swap Approved", 
                          message=f"You have been assigned the shift on {shift.shift_date}",
                          type="success", link="shifts")
        db.session.add(n1)
        db.session.add(n2)
        
        db.session.commit()
        flash('Shift swap approved successfully.', 'success')
        return redirect(url_for('shifts'))

    @app.route('/shift/reject/<int:shift_id>', methods=['POST'], endpoint='reject_swap')
    @login_required
    @role_required('administrator')
    def reject_swap_view(shift_id):
        from models import Shift, Notification
        shift = Shift.query.get_or_404(shift_id)
        if shift.status != 'Claimed':
            flash('Invalid status.', 'danger')
            return redirect(url_for('shifts'))
        
        claimant_id = shift.claimed_by_id
        shift.status = 'Posted' # Put back on marketplace
        shift.claimed_by_id = None
        
        n = Notification(user_id=claimant_id, title="Shift Claim Rejected", 
                         message=f"Your claim for the shift on {shift.shift_date} was rejected by management.",
                         type="danger", link="shifts")
        db.session.add(n)
        db.session.commit()
        
        flash('Swap request rejected.', 'info')
        return redirect(url_for('shifts'))

    @app.route('/appointment', methods=['GET', 'POST'])
    @login_required
    @role_required('doctor', 'receptionist', 'patient', 'administrator')
    def appointment_section():
        update_expired_appointments()
        if request.method == 'POST':
            if current_user.role == 'patient':
                patient = current_user.patient_profile
                if not patient:
                    flash('Patient profile not found.', 'danger')
                    return redirect(url_for('dashboard'))
                patient_id = patient.id
            else:
                patient_id = request.form.get('patient_id')
                
            doctor_id = request.form.get('doctor_id')
            appointment_date_str = request.form.get('appointment_date')
            notes = request.form.get('notes')
            
            # Simple string to datetime parsing for MVP (assuming HTML5 datetime-local format YYYY-MM-DDTHH:MM)
            try:
                appt_date = datetime.strptime(appointment_date_str, '%Y-%m-%dT%H:%M')
                new_appt = Appointment(
                    patient_id=patient_id,
                    doctor_id=doctor_id,
                    appointment_date=appt_date,
                    notes=notes
                )
                db.session.add(new_appt)
                
                # Create Notification for relevant staff
                staff_users = User.query.filter(User.role.in_(['administrator', 'receptionist'])).all()
                for user in staff_users:
                    notif = Notification(
                        user_id=user.id,
                        title="New Appointment",
                        message=f"Appointment scheduled for Patient #{patient_id}",
                        type="info",
                        link="appointment_section"
                    )
                    db.session.add(notif)
                
                db.session.commit()
                flash('Appointment scheduled successfully!', 'success')
            except Exception as e:
                db.session.rollback()
                flash(f'Error scheduling appointment: {str(e)}', 'danger')
            return redirect(url_for('appointment_section'))
            
        if current_user.role == 'patient':
            patient = current_user.patient_profile
            if patient:
                appointments = Appointment.query.filter_by(patient_id=patient.id).order_by(Appointment.appointment_date.desc()).all()
                patients = [patient]
            else:
                appointments = []
                patients = []
        else:
            appointments = Appointment.query.order_by(Appointment.appointment_date.desc()).all()
            patients = Patient.query.all()
            
        doctors = Doctor.query.all()
        return render_template('appointments.html', section_title='Appointments', appointments=appointments, patients=patients, doctors=doctors)

    @app.route('/appointment/edit/<int:id>', methods=['GET', 'POST'])
    @login_required
    @role_required('doctor', 'receptionist', 'administrator')
    def edit_appointment(id):
        appointment = Appointment.query.get_or_404(id)
        if request.method == 'POST':
            appointment.patient_id = request.form.get('patient_id')
            appointment.doctor_id = request.form.get('doctor_id')
            appointment_date_str = request.form.get('appointment_date')
            appointment.notes = request.form.get('notes')
            appointment.status = request.form.get('status')
            try:
                appointment.appointment_date = datetime.strptime(appointment_date_str, '%Y-%m-%dT%H:%M')
                db.session.commit()
                flash('Appointment updated successfully.', 'success')
                return redirect(url_for('appointment_section'))
            except Exception as e:
                db.session.rollback()
                flash(f'Error updating appointment: {str(e)}', 'danger')
        
        patients = Patient.query.all()
        doctors = Doctor.query.all()
        return render_template('edit_appointment.html', appointment=appointment, patients=patients, doctors=doctors, section_title='Edit Appointment')

    @app.route('/appointment/delete/<int:id>', methods=['POST'])
    @login_required
    @role_required('doctor', 'receptionist', 'administrator')
    def delete_appointment(id):
        appointment = Appointment.query.get_or_404(id)
        try:
            db.session.delete(appointment)
            db.session.commit()
            flash('Appointment cancelled and removed.', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error deleting appointment.', 'danger')
        return redirect(url_for('appointment_section'))

    @app.route('/vitals/record/<int:patient_id>', methods=['POST'])
    @login_required
    @role_required('doctor', 'nurse', 'receptionist')
    def record_vitals(patient_id):
        patient = Patient.query.get_or_404(patient_id)
        
        new_vitals = Vitals(
            patient_id=patient_id,
            recorded_by=current_user.id,
            temperature=request.form.get('temperature'),
            blood_pressure=request.form.get('blood_pressure'),
            pulse_rate=request.form.get('pulse_rate'),
            respiratory_rate=request.form.get('respiratory_rate'),
            oxygen_saturation=request.form.get('oxygen_saturation'),
            weight=request.form.get('weight'),
            height=request.form.get('height')
        )
        
        try:
            db.session.add(new_vitals)
            db.session.commit()
            flash(f'Vitals recorded for {patient.name}.', 'success')
            
            # If this was from an appointment, link it
            appt_id = request.form.get('appointment_id')
            if appt_id:
                appt = Appointment.query.get(appt_id)
                if appt:
                    appt.vitals_id = new_vitals.id
                    db.session.commit()
                    
        except Exception as e:
            db.session.rollback()
            flash(f'Error recording vitals: {str(e)}', 'danger')
            
        return redirect(request.referrer or url_for('dashboard'))

    @app.route('/opd')
    @login_required
    @role_required('doctor', 'nurse', 'receptionist', 'administrator')
    def opd_section():
        update_expired_appointments()
        today = datetime.now().date()
        appointments = Appointment.query.filter(
            db.func.date(Appointment.appointment_date) == today,
            Appointment.status == 'Scheduled'
        ).order_by(Appointment.appointment_date.asc()).all()
        
        return render_template('opd.html', appointments=appointments, section_title='OPD Management')

    @app.route('/ipd')
    @login_required
    @role_required('doctor', 'nurse', 'administrator')
    def ipd_section():
        # List currently admitted patients
        admissions = Ward.query.filter_by(status='Occupied').order_by(Ward.admission_date.desc()).all()
        return render_template('ipd.html', admissions=admissions, section_title='IPD Management')

    @app.route('/ipd/discharge/<int:admission_id>', methods=['POST'])
    @login_required
    @role_required('doctor', 'administrator')
    def discharge_patient(admission_id):
        admission = Ward.query.get_or_404(admission_id)
        admission.status = 'Discharged'
        admission.discharge_date = datetime.now()
        admission.discharge_summary = request.form.get('discharge_summary')
        
        patient = admission.patient
        patient.current_status = 'Discharged'
        
        try:
            db.session.commit()
            flash(f'Patient {patient.name} discharged successfully.', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error discharging patient: {str(e)}', 'danger')
            
        return redirect(url_for('ipd_section'))

    @app.route('/billing', methods=['GET', 'POST'])
    @login_required
    @role_required('receptionist', 'administrator', 'pharmacist', 'patient')
    def billing_section():
        if request.method == 'POST':
            patient_id = request.form.get('patient_id')
            amount = request.form.get('amount')
            description = request.form.get('description')
            
            new_bill = Billing(
                patient_id=patient_id,
                amount=float(amount),
                description=description
            )
            try:
                db.session.add(new_bill)
                
                # Create Notification for billing staff
                staff_users = User.query.filter(User.role.in_(['administrator', 'receptionist'])).all()
                for user in staff_users:
                    notif = Notification(
                        user_id=user.id,
                        title="New Invoice Created",
                        message=f"Manual invoice for Patient #{patient_id} - ₹{amount}",
                        type="success",
                        link="billing_section"
                    )
                    db.session.add(notif)
                
                db.session.commit()
                flash('Invoice created successfully!', 'success')
            except Exception as e:
                db.session.rollback()
                flash(f'Error creating invoice: {str(e)}', 'danger')
            return redirect(url_for('billing_section'))
            
        if current_user.role == 'patient':
            patient = current_user.patient_profile
            if patient:
                bills = Billing.query.filter_by(patient_id=patient.id).order_by(Billing.date_issued.desc()).all()
                patients = [patient]
            else:
                bills = []
                patients = []
        else:
            bills = Billing.query.order_by(Billing.date_issued.desc()).all()
            patients = Patient.query.all()
            
        return render_template('billing.html', section_title='Billing', bills=bills, patients=patients)

    @app.route('/billing/edit/<int:id>', methods=['GET', 'POST'])
    @login_required
    @role_required('receptionist', 'administrator', 'pharmacist')
    def edit_billing(id):
        bill = Billing.query.get_or_404(id)
        if request.method == 'POST':
            bill.patient_id = request.form.get('patient_id')
            bill.amount = float(request.form.get('amount'))
            bill.description = request.form.get('description')
            bill.status = request.form.get('status')
            try:
                db.session.commit()
                flash('Invoice updated successfully.', 'success')
                return redirect(url_for('billing_section'))
            except Exception as e:
                db.session.rollback()
                flash(f'Error updating invoice: {str(e)}', 'danger')
        
        patients = Patient.query.all()
        return render_template('edit_billing.html', bill=bill, patients=patients, section_title='Edit Invoice')

    @app.route('/billing/delete/<int:id>', methods=['POST'])
    @login_required
    @role_required('administrator')
    def delete_billing(id):
        bill = Billing.query.get_or_404(id)
        try:
            db.session.delete(bill)
            db.session.commit()
            flash('Invoice deleted.', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error deleting invoice.', 'danger')
        return redirect(url_for('billing_section'))
        
    @app.route('/billing/generate/<int:patient_id>', methods=['POST'])
    @login_required
    @role_required('receptionist', 'administrator', 'pharmacist')
    def generate_patient_invoice(patient_id):
        patient = Patient.query.get_or_404(patient_id)
        
        # Aggregate Unbilled Lab Tests
        unbilled_labs = Laboratory.query.filter_by(patient_id=patient_id, is_billed=False).all()
        # Aggregate Unbilled Ward Admissions
        unbilled_wards = Ward.query.filter_by(patient_id=patient_id, is_billed=False).all()
        # Aggregate Unbilled Prescriptions
        unbilled_prescriptions = Prescription.query.filter_by(patient_id=patient_id, is_billed=False).all()
        
        if not unbilled_labs and not unbilled_wards and not unbilled_prescriptions:
            flash(f'No unbilled items found for {patient.name}.', 'info')
            return redirect(url_for('billing_section'))
            
        total_amount = 0.0
        details = []
        
        # Add Consultation Fee (Default)
        consult_fee = 200.0
        total_amount += consult_fee
        details.append(f"General Consultation Fee: ₹{consult_fee}")
        
        for lab in unbilled_labs:
            total_amount += lab.price
            details.append(f"Lab Test: {lab.test_name} - ₹{lab.price}")
            lab.is_billed = True
            
        for ward in unbilled_wards:
            days = 1 # Minimum 1 day
            if ward.discharge_date:
                days = (ward.discharge_date - ward.admission_date).days
                if days < 1: days = 1
            else:
                days = (datetime.now() - ward.admission_date).days
                if days < 1: days = 1
                
            stay_cost = days * ward.daily_rate
            total_amount += stay_cost
            details.append(f"Ward Stay: Bed {ward.bed_number} ({days} days) - ₹{stay_cost}")
            ward.is_billed = True
            
        for prescription in unbilled_prescriptions:
            cost = prescription.quantity * prescription.price_at_dispensing
            total_amount += cost
            details.append(f"Pharmacy: {prescription.drug.drug_name} x{prescription.quantity} - ₹{cost}")
            prescription.is_billed = True
            
        # Create Invoice
        import random, string
        invoice_no = "INV-" + ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
        
        new_bill = Billing(
            patient_id=patient_id,
            invoice_no=invoice_no,
            amount=total_amount,
            description="\n".join(details),
            status='Unpaid'
        )
        
        try:
            db.session.add(new_bill)
            
            # Create Notification for patient billing
            staff_users = User.query.filter(User.role.in_(['administrator', 'receptionist'])).all()
            for user in staff_users:
                notif = Notification(
                    user_id=user.id,
                    title="Invoice Generated",
                    message=f"{invoice_no} for Patient #{patient_id}",
                    type="success",
                    link="billing_section"
                )
                db.session.add(notif)
            
            db.session.commit()
            flash(f'Invoice {invoice_no} generated successfully!', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error generating invoice: {str(e)}', 'danger')
            
        return redirect(url_for('billing_section'))

    @app.route('/billing/invoice/<int:id>')
    @login_required
    def view_invoice(id):
        bill = Billing.query.get_or_404(id)
        # Security check for patients
        if current_user.role == 'patient':
            patient = current_user.patient_profile
            if not patient or bill.patient_id != patient.id:
                flash('Access denied. You can only view your own invoices.', 'danger')
                return redirect(url_for('dashboard'))
        return render_template('invoice.html', bill=bill, section_title='Invoice Details')

    @app.route('/laboratory', methods=['GET', 'POST'])
    @login_required
    @role_required('doctor', 'nurse', 'administrator', 'patient')
    def laboratory():
        if request.method == 'POST':
            patient_id = request.form.get('patient_id')
            doctor_id = request.form.get('doctor_id')
            test_name = request.form.get('test_name')
            
            new_test = Laboratory(
                patient_id=patient_id,
                doctor_id=doctor_id,
                test_name=test_name
            )
            try:
                db.session.add(new_test)
                
                # Create Notification for lab technicians/doctors
                technicians = User.query.filter(User.role.in_(['administrator', 'doctor'])).all()
                for user in technicians:
                    notif = Notification(
                        user_id=user.id,
                        title="New Lab Test Request",
                        message=f"{test_name} for Patient #{patient_id}",
                        type="purple",
                        link="laboratory"
                    )
                    db.session.add(notif)

                db.session.commit()
                flash('Lab test requested successfully!', 'success')
            except Exception as e:
                db.session.rollback()
                flash(f'Error requesting test: {str(e)}', 'danger')
            return redirect(url_for('laboratory'))
            
        if current_user.role == 'patient':
            patient = current_user.patient_profile
            if patient:
                tests = Laboratory.query.filter_by(patient_id=patient.id).order_by(Laboratory.date_requested.desc()).all()
                patients = [patient]
            else:
                tests = []
                patients = []
        else:
            tests = Laboratory.query.order_by(Laboratory.date_requested.desc()).all()
            patients = Patient.query.all()
            
        doctors = Doctor.query.all()
        return render_template('laboratory.html', section_title='Laboratory', tests=tests, patients=patients, doctors=doctors)

    @app.route('/laboratory/edit/<int:id>', methods=['GET', 'POST'])
    @login_required
    @role_required('doctor', 'nurse', 'administrator')
    def edit_laboratory(id):
        test = Laboratory.query.get_or_404(id)
        if request.method == 'POST':
            test.patient_id = request.form.get('patient_id')
            test.doctor_id = request.form.get('doctor_id')
            test.test_name = request.form.get('test_name')
            test.status = request.form.get('status')
            test.result = request.form.get('result')
            try:
                db.session.commit()
                flash('Lab test updated successfully.', 'success')
                return redirect(url_for('laboratory'))
            except Exception as e:
                db.session.rollback()
                flash(f'Error updating lab test: {str(e)}', 'danger')
        
        patients = Patient.query.all()
        doctors = Doctor.query.all()
        return render_template('edit_laboratory.html', test=test, patients=patients, doctors=doctors, section_title='Edit Lab Test')

    @app.route('/laboratory/delete/<int:id>', methods=['POST'])
    @login_required
    @role_required('doctor', 'administrator')
    def delete_laboratory(id):
        test = Laboratory.query.get_or_404(id)
        try:
            db.session.delete(test)
            db.session.commit()
            flash('Lab test record deleted.', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error deleting lab test.', 'danger')
        return redirect(url_for('laboratory'))

    @app.route('/ward', methods=['GET', 'POST'])
    @login_required
    @role_required('doctor', 'nurse', 'administrator', 'patient')
    def ward():
        if request.method == 'POST':
            patient_id = request.form.get('patient_id')
            bed_number = request.form.get('bed_number')
            
            new_admission = Ward(
                patient_id=patient_id,
                bed_number=bed_number
            )
            try:
                db.session.add(new_admission)
                
                # Create Notification for nurses/admins
                staff_users = User.query.filter(User.role.in_(['administrator', 'nurse'])).all()
                for user in staff_users:
                    notif = Notification(
                        user_id=user.id,
                        title="New Ward Admission",
                        message=f"Bed {bed_number} occupied by Patient #{patient_id}",
                        type="warning",
                        link="ward"
                    )
                    db.session.add(notif)
                
                db.session.commit()
                flash('Patient admitted to ward successfully!', 'success')
            except Exception as e:
                db.session.rollback()
                flash(f'Error admitting patient: {str(e)}', 'danger')
            return redirect(url_for('ward'))
            
        if current_user.role == 'patient':
            patient = current_user.patient_profile
            if patient:
                admissions = Ward.query.filter_by(patient_id=patient.id).order_by(Ward.admission_date.desc()).all()
                patients = [patient]
            else:
                admissions = []
                patients = []
        else:
            admissions = Ward.query.order_by(Ward.admission_date.desc()).all()
            patients = Patient.query.all()
            
        return render_template('ward.html', section_title='Ward Management', admissions=admissions, patients=patients)

    @app.route('/ward/edit/<int:id>', methods=['GET', 'POST'])
    @login_required
    @role_required('doctor', 'nurse', 'administrator')
    def edit_ward(id):
        admission = Ward.query.get_or_404(id)
        if request.method == 'POST':
            admission.patient_id = request.form.get('patient_id')
            admission.bed_number = request.form.get('bed_number')
            admission.status = request.form.get('status')
            admission.nursing_notes = request.form.get('nursing_notes')
            admission.treatment_plan = request.form.get('treatment_plan')
            discharge_date_str = request.form.get('discharge_date')
            try:
                if discharge_date_str:
                    admission.discharge_date = datetime.strptime(discharge_date_str, '%Y-%m-%d')
                else:
                    admission.discharge_date = None
                db.session.commit()
                flash('Admission details updated successfully.', 'success')
                return redirect(url_for('ward'))
            except Exception as e:
                db.session.rollback()
                flash(f'Error updating admission: {str(e)}', 'danger')
        
        patients = Patient.query.all()
        return render_template('edit_ward.html', admission=admission, patients=patients, section_title='Edit Admission')

    @app.route('/ward/delete/<int:id>', methods=['POST'])
    @login_required
    @role_required('administrator')
    def delete_ward(id):
        admission = Ward.query.get_or_404(id)
        try:
            db.session.delete(admission)
            db.session.commit()
            flash('Admission record deleted.', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error deleting admission record.', 'danger')
        return redirect(url_for('ward'))

    @app.route('/pharmacy', methods=['GET', 'POST'])
    @login_required
    @role_required('doctor', 'pharmacist', 'administrator')
    def pharmacy():
        if request.method == 'POST':
            # Check if it's a dispense action or an inventory update
            if 'patient_id' in request.form:
                # Dispense action
                patient_id = request.form.get('patient_id')
                drug_id = request.form.get('drug_id')
                quantity = int(request.form.get('quantity'))
                
                drug = Pharmacy.query.get(drug_id)
                if drug and drug.quantity_in_stock >= quantity:
                    # Create Prescription record
                    new_prescription = Prescription(
                        patient_id=patient_id,
                        drug_id=drug_id,
                        quantity=quantity,
                        price_at_dispensing=drug.price
                    )
                    # Deduct from stock
                    drug.quantity_in_stock -= quantity
                    
                    db.session.add(new_prescription)
                    db.session.commit()
                    flash(f'Dispensed {quantity} {drug.drug_name} to Patient #{patient_id}.', 'success')
                else:
                    flash('Insufficient stock or invalid drug.', 'danger')
                return redirect(url_for('pharmacy'))
            else:
                # Original inventory update logic
                drug_name = request.form.get('drug_name')
                quantity = request.form.get('quantity_in_stock')
                price = request.form.get('price')
                
                new_drug = Pharmacy(
                    drug_name=drug_name,
                    quantity_in_stock=int(quantity),
                    price=float(price)
                )
                try:
                    db.session.add(new_drug)
                    db.session.commit()
                    flash('Drug added to inventory successfully!', 'success')
                except Exception as e:
                    db.session.rollback()
                    flash(f'Error adding drug: {str(e)}', 'danger')
                return redirect(url_for('pharmacy'))
            
        inventory = Pharmacy.query.order_by(Pharmacy.drug_name).all()
        patients = Patient.query.all()
        return render_template('pharmacy.html', section_title='Pharmacy Inventory', inventory=inventory, patients=patients)

    @app.route('/notifications/mark-read', methods=['POST'])
    @login_required
    def mark_notifications_read():
        Notification.query.filter_by(user_id=current_user.id, is_read=False).update({'is_read': True})
        db.session.commit()
        return '', 204

    @app.route('/pharmacy/edit/<int:id>', methods=['GET', 'POST'])
    @login_required
    @role_required('doctor', 'pharmacist', 'administrator')
    def edit_pharmacy(id):
        drug = Pharmacy.query.get_or_404(id)
        if request.method == 'POST':
            drug.drug_name = request.form.get('drug_name')
            drug.quantity_in_stock = int(request.form.get('quantity_in_stock'))
            drug.price = float(request.form.get('price'))
            try:
                db.session.commit()
                flash('Drug details updated successfully.', 'success')
                return redirect(url_for('pharmacy'))
            except Exception as e:
                db.session.rollback()
                flash(f'Error updating drug: {str(e)}', 'danger')
        
        return render_template('edit_pharmacy.html', drug=drug, section_title='Edit Drug')

    @app.route('/pharmacy/delete/<int:id>', methods=['POST'])
    @login_required
    @role_required('administrator', 'pharmacist')
    def delete_pharmacy(id):
        drug = Pharmacy.query.get_or_404(id)
        try:
            db.session.delete(drug)
            db.session.commit()
            flash('Drug removed from inventory.', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error removing drug.', 'danger')
        return redirect(url_for('pharmacy'))

    @app.route('/reports')
    @login_required
    @role_required('administrator')
    def reports():
        update_expired_appointments()
        from sqlalchemy import func
        
        # 1. Demographics
        demographics_data = db.session.query(Patient.gender, func.count(Patient.id)).group_by(Patient.gender).all()
        demo_labels = [str(d[0]) for d in demographics_data]
        demo_values = [int(d[1]) for d in demographics_data]

        # 2. Appointment Status
        app_status_data = db.session.query(Appointment.status, func.count(Appointment.id)).group_by(Appointment.status).all()
        app_labels = [str(a[0]) for a in app_status_data]
        app_values = [int(a[1]) for a in app_status_data]

        # 3. Billing Revenue
        billing_data = db.session.query(Billing.status, func.sum(Billing.amount)).group_by(Billing.status).all()
        bill_labels = [str(b[0]) for b in billing_data]
        bill_values = [float(b[1]) if b[1] is not None else 0.0 for b in billing_data]

        # 4. Ward Occupancy
        ward_data = db.session.query(Ward.status, func.count(Ward.id)).group_by(Ward.status).all()
        ward_labels = [str(w[0]) for w in ward_data]
        ward_values = [int(w[1]) for w in ward_data]

        # 5. Pharmacy Usage (Top 5 Drugs)
        pharmacy_data = db.session.query(Pharmacy.drug_name, func.sum(Prescription.quantity)).join(Prescription).group_by(Pharmacy.drug_name).order_by(func.sum(Prescription.quantity).desc()).limit(5).all()
        pharm_labels = [str(p[0]) for p in pharmacy_data]
        pharm_values = [int(p[1]) if p[1] is not None else 0 for p in pharmacy_data]

        # 6. Laboratory Status
        lab_status_data = db.session.query(Laboratory.status, func.count(Laboratory.id)).group_by(Laboratory.status).all()
        lab_labels = [str(l[0]) for l in lab_status_data]
        lab_values = [int(l[1]) for l in lab_status_data]

        chart_data = {
            'demographics': {'labels': demo_labels, 'values': demo_values},
            'appointments': {'labels': app_labels, 'values': app_values},
            'billing': {'labels': bill_labels, 'values': bill_values},
            'ward': {'labels': ward_labels, 'values': ward_values},
            'pharmacy': {'labels': pharm_labels, 'values': pharm_values},
            'laboratory': {'labels': lab_labels, 'values': lab_values}
        }

        return render_template('reports.html', section_title='System Analytics & Reports', chart_data=chart_data)

    @app.route('/ehr')
    @login_required
    @role_required('administrator', 'doctor', 'nurse', 'receptionist')
    def ehr_index():
        query = request.args.get('query', '')
        if query:
            patients = Patient.query.filter(Patient.name.ilike(f'%{query}%')).all()
        else:
            patients = Patient.query.order_by(Patient.name).limit(20).all()
        return render_template('ehr_index.html', patients=patients, query=query, section_title='EHR Search')

    @app.route('/ehr/<int:patient_id>')
    @login_required
    def ehr_detail(patient_id):
        try:
            patient = Patient.query.get_or_404(patient_id)
            
            # Security check for patients
            if current_user.role == 'patient':
                if not current_user.patient_profile or current_user.patient_profile.id != patient.id:
                    flash('Access denied.', 'danger')
                    return redirect(url_for('dashboard'))

            # Aggregate Timeline Data
            timeline = []
            
            # 1. Appointments
            for a in patient.appointments:
                doctor_name = f"Dr. {a.doctor.name}" if a.doctor else "Unassigned Doctor"
                timeline.append({
                    'type': 'appointment',
                    'title': f'Appointment with {doctor_name}',
                    'description': a.notes or 'Routine consult',
                    'date': a.appointment_date,
                    'status': a.status,
                    'icon': 'fa-calendar-check',
                    'bg': 'bg-blue'
                })
                
            # 2. Lab Tests
            for l in patient.lab_tests:
                timeline.append({
                    'type': 'lab',
                    'title': f'Lab Test: {l.test_name}',
                    'description': f'Result: {l.result}' if l.result else 'Pending results',
                    'date': l.date_requested,
                    'status': l.status,
                    'icon': 'fa-flask-vial',
                    'bg': 'bg-purple'
                })
                
            # 3. Clinical Records (New EHR Notes)
            for c in patient.clinical_records:
                doc_name = f"Dr. {c.doctor.name}" if c.doctor else "Unknown Doctor"
                timeline.append({
                    'type': 'clinical',
                    'id': c.id,
                    'title': f'Clinical Note - {doc_name}',
                    'description': f'Diagnosis: {c.diagnosis}\n\nNotes: {c.notes}\n\nTreatment: {c.treatment}',
                    'date': c.created_at,
                    'icon': 'fa-notes-medical',
                    'bg': 'bg-green'
                })
                
            # 4. Ward Admissions
            for w in patient.ward_admissions:
                try:
                    admission_str = w.admission_date.strftime("%Y-%m-%d") if w.admission_date and hasattr(w.admission_date, 'strftime') else str(w.admission_date or "N/A")
                    discharge_str = w.discharge_date.strftime("%Y-%m-%d") if w.discharge_date and hasattr(w.discharge_date, 'strftime') else str(w.discharge_date or "")
                    desc = f'Admitted on {admission_str}' + (f', Discharged on {discharge_str}' if discharge_str else '')
                except:
                    desc = "Admission details unavailable"
                    
                timeline.append({
                    'type': 'ward',
                    'title': f'Ward Admission - Bed {w.bed_number}',
                    'description': desc,
                    'date': w.admission_date,
                    'icon': 'fa-bed',
                    'bg': 'bg-orange'
                })

            # 5. Prescriptions
            for p in patient.prescriptions:
                drug_name = p.drug.drug_name if p.drug else "Unknown Medication"
                timeline.append({
                    'type': 'pharmacy',
                    'title': f'Medication Dispensed: {drug_name}',
                    'description': f'Qty: {p.quantity}',
                    'date': p.date_dispensed,
                    'icon': 'fa-pills',
                    'bg': 'bg-red'
                })

            # Sort timeline by date descending, handle None dates
            try:
                timeline.sort(key=lambda x: x['date'] or datetime.min, reverse=True)
            except Exception as sort_err:
                print(f"DEBUG SORT ERROR: {sort_err}")
                # Fallback: no sort or simpler sort
                pass
            
            doctors = Doctor.query.all()
            return render_template('ehr_detail.html', patient=patient, timeline=timeline, doctors=doctors, section_title=f'EHR: {patient.name}')
        except Exception as e:
            print(f"DEBUG EHR ERROR: {e}")
            import traceback
            traceback.print_exc()
            return f"Internal Server Error: {str(e)}", 500

    @app.route('/ehr/clinical-record/add/<int:patient_id>', methods=['POST'])
    @login_required
    @role_required('doctor', 'administrator')
    def add_clinical_record(patient_id):
        patient = Patient.query.get_or_404(patient_id)
        doctor_id = request.form.get('doctor_id')
        diagnosis = request.form.get('diagnosis')
        notes = request.form.get('notes')
        treatment = request.form.get('treatment')
        
        new_record = ClinicalRecord(
            patient_id=patient.id,
            doctor_id=doctor_id,
            diagnosis=diagnosis,
            notes=notes,
            treatment=treatment
        )
        
        try:
            db.session.add(new_record)
            db.session.commit()
            flash('Clinical record added to EHR.', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding record: {str(e)}', 'danger')
            
        return redirect(url_for('ehr_detail', patient_id=patient.id))

    @app.route('/ehr/allergy/add/<int:patient_id>', methods=['POST'])
    @login_required
    @role_required('doctor', 'nurse', 'administrator')
    def add_allergy(patient_id):
        patient = Patient.query.get_or_404(patient_id)
        name = request.form.get('allergy_name')
        severity = request.form.get('severity')
        notes = request.form.get('notes')
        
        new_allergy = Allergy(
            patient_id=patient.id,
            allergy_name=name,
            severity=severity,
            notes=notes
        )
        
        try:
            db.session.add(new_allergy)
            db.session.commit()
            flash('Allergy added.', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding allergy: {str(e)}', 'danger')
            
        return redirect(url_for('ehr_detail', patient_id=patient.id))

    @app.route('/ehr/condition/add/<int:patient_id>', methods=['POST'])
    @login_required
    @role_required('doctor', 'nurse', 'administrator')
    def add_condition(patient_id):
        patient = Patient.query.get_or_404(patient_id)
        name = request.form.get('condition_name')
        status = request.form.get('status')
        notes = request.form.get('notes')
        
        new_condition = ChronicCondition(
            patient_id=patient.id,
            condition_name=name,
            status=status,
            notes=notes
        )
        
        try:
            db.session.add(new_condition)
            db.session.commit()
            flash('Chronic condition updated.', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating condition: {str(e)}', 'danger')
            
        return redirect(url_for('ehr_detail', patient_id=patient.id))

    @app.route('/ehr/clinical-record/delete/<int:record_id>', methods=['POST'], endpoint='ehr_delete_clinical_record')
    @login_required
    @role_required('doctor', 'administrator')
    def ehr_delete_clinical_record_view(record_id):
        record = ClinicalRecord.query.get_or_404(record_id)
        patient_id = record.patient_id
        try:
            db.session.delete(record)
            db.session.commit()
            flash('Clinical record deleted.', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error deleting record: {str(e)}', 'danger')
        return redirect(url_for('ehr_detail', patient_id=patient_id))

    @app.route('/ehr/allergy/delete/<int:allergy_id>', methods=['POST'], endpoint='ehr_delete_allergy')
    @login_required
    @role_required('doctor', 'nurse', 'administrator')
    def ehr_delete_allergy_view(allergy_id):
        allergy = Allergy.query.get_or_404(allergy_id)
        patient_id = allergy.patient_id
        try:
            db.session.delete(allergy)
            db.session.commit()
            flash('Allergy record removed.', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error removing allergy: {str(e)}', 'danger')
        return redirect(url_for('ehr_detail', patient_id=patient_id))

    @app.route('/ehr/condition/delete/<int:condition_id>', methods=['POST'], endpoint='ehr_delete_condition')
    @login_required
    @role_required('doctor', 'nurse', 'administrator')
    def ehr_delete_condition_view(condition_id):
        condition = ChronicCondition.query.get_or_404(condition_id)
        patient_id = condition.patient_id
        try:
            db.session.delete(condition)
            db.session.commit()
            flash('Chronic condition record removed.', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error removing condition: {str(e)}', 'danger')
        return redirect(url_for('ehr_detail', patient_id=patient_id))

    @app.route('/ehr/clinical-record/edit/<int:record_id>', methods=['POST'], endpoint='ehr_edit_clinical_record')
    @login_required
    @role_required('doctor', 'administrator')
    def ehr_edit_clinical_record_view(record_id):
        record = ClinicalRecord.query.get_or_404(record_id)
        record.diagnosis = request.form.get('diagnosis')
        record.notes = request.form.get('notes')
        record.treatment = request.form.get('treatment')
        try:
            db.session.commit()
            flash('Clinical record updated.', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating record: {str(e)}', 'danger')
        return redirect(url_for('ehr_detail', patient_id=record.patient_id))

    @app.route('/ehr/allergy/edit/<int:allergy_id>', methods=['POST'], endpoint='ehr_edit_allergy')
    @login_required
    @role_required('doctor', 'nurse', 'administrator')
    def ehr_edit_allergy_view(allergy_id):
        allergy = Allergy.query.get_or_404(allergy_id)
        allergy.allergy_name = request.form.get('allergy_name')
        allergy.severity = request.form.get('severity')
        allergy.notes = request.form.get('notes')
        try:
            db.session.commit()
            flash('Allergy record updated.', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating allergy: {str(e)}', 'danger')
        return redirect(url_for('ehr_detail', patient_id=allergy.patient_id))

    @app.route('/ehr/condition/edit/<int:condition_id>', methods=['POST'], endpoint='ehr_edit_condition')
    @login_required
    @role_required('doctor', 'nurse', 'administrator')
    def ehr_edit_condition_view(condition_id):
        condition = ChronicCondition.query.get_or_404(condition_id)
        condition.condition_name = request.form.get('condition_name')
        condition.status = request.form.get('status')
        condition.notes = request.form.get('notes')
        try:
            db.session.commit()
            flash('Chronic condition updated.', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating condition: {str(e)}', 'danger')
        return redirect(url_for('ehr_detail', patient_id=condition.patient_id))

    @app.route('/ehr/clear/<int:patient_id>', methods=['POST'], endpoint='ehr_clear')
    @login_required
    @role_required('administrator', 'doctor')
    def ehr_clear_view(patient_id):
        patient = Patient.query.get_or_404(patient_id)
        try:
            ClinicalRecord.query.filter_by(patient_id=patient.id).delete()
            Allergy.query.filter_by(patient_id=patient.id).delete()
            ChronicCondition.query.filter_by(patient_id=patient.id).delete()
            db.session.commit()
            flash(f'EHR medical history cleared for {patient.name}.', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error clearing EHR: {str(e)}', 'danger')
        return redirect(url_for('ehr_detail', patient_id=patient.id))
