import streamlit as st
from database.crud import get_user_by_username
from utils.security import verify_password
from utils.helpers import safe_text
from database.base import get_session

def authenticate_user(username: str, password: str):
    with get_session() as session:
        user = get_user_by_username(session, username)
        if not user:
            return False
        if not verify_password(password, user.hashed_password):
            return False
        return user

def render_login():
    """Show logout message if redirected from logout"""
    if "logout_success" in st.session_state:
        st.success("You've been successfully logged out!")
        del st.session_state["logout_success"]
    
    st.title("📊 Progress Track - M&E Tool Login")
    
    with st.form("login_form", clear_on_submit=True):
        username = st.text_input("Username", placeholder="Enter your username")
        password = st.text_input("Password", type="password", placeholder="Enter your password")
        submitted = st.form_submit_button("Login", use_container_width=True)
        
        if submitted:
            if not username or not password:
                st.error("Both username and password are required")
            else:
                user = authenticate_user(username, password)
                if user:
                    st.session_state.user = user
                    st.session_state.authenticated = True
                    st.success(f"Welcome back, {safe_text(user.full_name)}!")
                    st.session_state.redirect_to_dashboard = True
                    st.rerun()
                else:
                    st.error("Invalid username or password")
    
    st.markdown("---")
    st.write("Need help? Contact admin")

def render_logout():
    if "user" in st.session_state:
        user = st.session_state.pop("user")
        st.session_state.authenticated = False
        st.session_state.logout_success = True
        st.success(f"You've been logged out. Goodbye {safe_text(user.full_name)}!")
        st.rerun()
    else:
        st.info("You were not logged in")