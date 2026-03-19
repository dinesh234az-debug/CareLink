from app import create_app
from models import User
from extensions import db

app = create_app()
with app.app_context():
    admin = User.query.filter_by(role='administrator').first()
    if admin:
        print(f"ADMIN_EMAIL: {admin.email}")
    else:
        print("NO ADMIN FOUND")
