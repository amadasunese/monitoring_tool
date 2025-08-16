import streamlit as st
from utils.auth import requires_roles
from database.crud import get_all_users, update_user_status, create_user
from utils.helpers import safe_text
from utils.security import get_password_hash

@requires_roles("admin")
def render():
    st.title("Admin Management Panel")
    
    # User Management
    st.header("User Accounts")
    users = get_all_users()
    
    if users:
        user_data = [{
            "ID": u.id,
            "Username": safe_text(u.username),
            "Full Name": safe_text(u.full_name),
            "Role": u.role,
            "Status": "Active" if u.is_active else "Inactive",
            "Last Login": u.last_login.strftime("%Y-%m-%d %H:%M") if u.last_login else "Never"
        } for u in users]
        
        st.dataframe(user_data, use_container_width=True)
    else:
        st.info("No users found")
    
    # Create new user
    with st.expander("Create New User"):
        with st.form("user_form"):
            cols = st.columns(2)
            username = cols[0].text_input("Username*")
            email = cols[1].text_input("Email*")
            full_name = st.text_input("Full Name")
            role = st.selectbox("Role", ["admin", "manager", "user"])
            password = st.text_input("Password*", type="password")
            is_active = st.checkbox("Active", value=True)
            
            if st.form_submit_button("Create User"):
                if username and email and password:
                    hashed_pw = get_password_hash(password)
                    create_user(username, email, hashed_pw, full_name, role, is_active)
                    st.success(f"User {safe_text(username)} created")
                else:
                    st.error("Required fields: Username, Email, Password")
    
    # Audit Logs
    st.header("Audit Logs")
    # to do: display audit logs implementation