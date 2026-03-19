from app import create_app
from extensions import db
from models import Shift, User
from datetime import datetime, timedelta
import random

def init_shifts():
    app = create_app()
    with app.app_context():
        # Create tables if they don't exist
        db.create_all()
        print("Database tables checked/created.")

        # Clear existing shifts to start fresh with new rules
        print("Clearing existing shifts...")
        db.session.query(Shift).delete()
        db.session.commit()

        # Get only staff users (nurses, receptionists, pharmacists)
        staff_roles = ['nurse', 'receptionist', 'pharmacist']
        staff_users = User.query.filter(User.role.in_(staff_roles)).all()
            
        if not staff_users:
            print("No staff users found. Please create some staff first.")
            return

        # Add shifts for the next 7 days
        today = datetime.now().date()
        shift_types = ['Morning', 'Evening', 'Night']
        
        for i in range(14): # 2 weeks of shifts
            shift_date = today + timedelta(days=i)
            for stype in shift_types:
                # Assign to random staff
                staff = random.choice(staff_users)
                
                # Some shifts are posted to marketplace
                status = 'Assigned'
                if random.random() < 0.2: # 20% chance to be posted
                    status = 'Posted'
                
                shift = Shift(
                    user_id=staff.id,
                    shift_date=shift_date,
                    shift_type=stype,
                    status=status,
                    notes=f"Regular {stype} shift"
                )
                db.session.add(shift)
        
        db.session.commit()
        print(f"Added {Shift.query.count()} sample shifts for staff.")

if __name__ == "__main__":
    init_shifts()
