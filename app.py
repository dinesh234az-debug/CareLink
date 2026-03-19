from flask import Flask
from extensions import db, bcrypt, login_manager
from routes import register_routes
import os
from datetime import datetime

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'carelink_secret_key_123'
    basedir = os.path.abspath(os.path.dirname(__file__))
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'carelink.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['TEMPLATES_AUTO_RELOAD'] = True

    db.init_app(app)
    bcrypt.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'login'
    login_manager.login_message_category = 'info'
    
    from models import User, Patient, Doctor, Staff, Appointment, Billing, Laboratory, Ward, Pharmacy, Notification
    
    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))
        
    register_routes(app)

    @app.template_filter('fdate')
    def format_datetime(value, format='%Y-%m-%d %H:%M'):
        if not value:
            return ""
        try:
            if isinstance(value, str):
                for fmt in ('%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M:%S.%f', '%Y-%m-%d', '%H:%M'):
                    try:
                        from datetime import datetime
                        value = datetime.strptime(value, fmt)
                        break
                    except:
                        continue
                else:
                    return str(value)
            
            if hasattr(value, 'strftime'):
                return value.strftime(format)
            return str(value)
        except Exception:
            return str(value)
    
    @app.context_processor
    def inject_notifications():
        from flask_login import current_user
        if not current_user.is_authenticated:
            return dict(global_notifications=[])
        try:
            from models import Notification
            notifications = Notification.query.filter_by(user_id=current_user.id, is_read=False).order_by(Notification.created_at.desc()).limit(10).all()
            return dict(global_notifications=notifications)
        except Exception as e:
            print(f"Error in inject_notifications: {e}")
            return dict(global_notifications=[])
    
    # Prevent browser caching of templates during development/general use
    @app.after_request
    def add_header(response):
        response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, post-check=0, pre-check=0, max-age=0'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '-1'
        return response
    
    with app.app_context():
        db.create_all()
    
    return app

if __name__ == '__main__':
    app = create_app()
    port = int(os.environ.get('PORT', 5001))
    app.run(debug=True, host='0.0.0.0', port=port)
