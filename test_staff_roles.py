from app import create_app
from extensions import db
from models import User, Staff
from flask import url_for

def test_staff_role_validation():
    app = create_app()
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False 
    
    with app.test_client() as client:
        # 1. Login
        print("Logging in as Administrator...")
        login_response = client.post('/login', data={
            'email': 'admin@carelink.in',
            'password': 'admin@2026'
        }, follow_redirects=True)
        
        if b'Logout' not in login_response.data:
            print(f"Login failed! Status: {login_response.status_code}")
            return

        print("Login successful.")

        # 2. Add New Staff with "Admin" (Should fail)
        print("--- Testing staff registration with 'Admin' role ---")
        reg_response = client.post('/staff', data={
            'name': 'Test Admin Staff',
            'role': 'Admin',
            'contact_number': '1234567890',
            'shift': 'Morning (06:00 - 14:00)'
        }, follow_redirects=True)
        
        if b'Role "Admin" is not allowed for staff members.' in reg_response.data:
            print("SUCCESS: Blocked 'Admin' in registration.")
        else:
            print("FAILURE: Did NOT block 'Admin' in registration or flash message missing.")
            # Print unique substring of HTML to check flash message presence
            print(f"Flash messages in HTML: {'Role \"Admin\"' in reg_response.get_data(as_text=True)}")

        # 3. Add New Staff with "Nurse" (Should succeed)
        print("--- Testing staff registration with 'Nurse' role ---")
        client.post('/staff', data={
            'name': 'Test Nurse Staff',
            'role': 'Nurse',
            'contact_number': '0987654321',
            'shift': 'Evening (14:00 - 22:00)'
        }, follow_redirects=True)
        
        with app.app_context():
            staff = Staff.query.filter_by(name='Test Nurse Staff').first()
            if staff:
                print(f"SUCCESS: Registered 'Nurse' (ID: {staff.id}).")
                staff_id = staff.id
            else:
                print("FAILURE: Could not find 'Nurse' in database.")
                return

        # 4. Edit Staff to "Admin" (Should fail)
        print(f"--- Testing staff edit ID {staff_id} to 'Admin' ---")
        edit_response = client.post(f'/staff/edit/{staff_id}', data={
            'name': 'Test Nurse Staff Updated',
            'role': 'Admin',
            'contact_number': '0987654321',
            'shift': 'Evening (14:00 - 22:00)'
        }, follow_redirects=True)
        
        if b'Role "Admin" is not allowed for staff members.' in edit_response.data:
            print("SUCCESS: Blocked 'Admin' in edit.")
        else:
            print("FAILURE: Did NOT block 'Admin' in edit or flash message missing.")
            # Check DB to see if it actually updated
            with app.app_context():
                staff_after = Staff.query.get(staff_id)
                print(f"Role in DB: {staff_after.role}")
                if staff_after.role == 'Nurse':
                    print("NOTE: The role stayed as 'Nurse', so the update WAS blocked.")
                else:
                    print(f"NOTE: The role was UPDATED to {staff_after.role}, so the update was NOT blocked.")

if __name__ == '__main__':
    test_staff_role_validation()
