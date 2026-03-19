from app import create_app
app = create_app()
with app.app_context():
    try:
        from flask import render_template
        # Mocking current_user since it's needed in context processors/templates
        from flask_login import login_user, UserMixin
        class MockUser(UserMixin):
            id = 1
            email = 'test@example.com'
            role = 'receptionist'
            def has_role(self, *roles): return True
        
        from extensions import db
        from models import User
        user = User.query.first()
        
        with app.test_request_context('/login'):
            print("Rendering login.html...")
            out = render_template('login.html')
            print("Success!")
            # print(out[:100])
    except Exception as e:
        import traceback
        traceback.print_exc()
