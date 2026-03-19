from app import create_app
from extensions import db
from models import User
import random

def update_scores():
    app = create_app()
    with app.app_context():
        staff_roles = ['nurse', 'receptionist', 'pharmacist']
        staff_users = User.query.filter(User.role.in_(staff_roles)).all()
        
        for user in staff_users:
            # Give random score between 4.2 and 5.0
            user.reliability_score = round(random.uniform(4.2, 5.0), 1)
        
        db.session.commit()
        print(f"Updated reliability scores for {len(staff_users)} staff members.")

if __name__ == "__main__":
    update_scores()
