from functools import wraps
from flask import abort
from flask_login import current_user

def role_required(*roles):
    """
    Decorator to restrict access based on user role.
    Administrator always has access.
    """
    def wrapper(fn):
        @wraps(fn)
        def decorated_view(*args, **kwargs):
            if not current_user.is_authenticated:
                # Let login_required handle the redirect
                return fn(*args, **kwargs)
            if not current_user.has_role(*roles):
                abort(403)
            return fn(*args, **kwargs)
        return decorated_view
    return wrapper
