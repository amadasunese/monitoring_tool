from database.base import get_session
from database.crud import get_user_by_username
from utils.security import verify_password
from streamlit import session_state as ss
import streamlit as st

def authenticate_user(username: str, password: str):
    with get_session() as session:
        user = get_user_by_username(session, username)
        if not user:
            return False
        if not verify_password(password, user.hashed_password):
            return False
        return user

def get_current_user():
    return ss.get("user")

def requires_roles(*roles):
    def decorator(func):
        def wrapper(*args, **kwargs):
            user = get_current_user()
            if not user:
                return login_redirect()
            if user.role not in roles:
                return access_denied()
            return func(*args, **kwargs)
        return wrapper
    return decorator

def login_redirect():
    ss["login_redirect"] = True
    st.error("Please login to access this page")
    return False

def access_denied():
    st.error("You don't have permission to access this resource")
    return False