import streamlit as st
from utils.styling import apply_global_styling, setup_sidebar
from ui import admin, auth, project_setup, data_entry, dashboard, export
from database.crud import update_last_login
from utils.helpers import apply_global_styles

# Apply global configurations
apply_global_styling()

# Initialize session state
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
    st.session_state.user = None

# Redirect to dashboard after successful login
if st.session_state.get("redirect_to_dashboard"):
    del st.session_state["redirect_to_dashboard"]
    menu = "Dashboard"
else:
    # Authentication check
    if not st.session_state.authenticated:
        auth.render_login()
        st.stop()

# Update last login on first authenticated access
if "last_login" not in st.session_state:
    update_last_login(st.session_state.user.id)
    st.session_state.last_login = True

# Setup navigation
menu_items = [
    {"label": "Dashboard", "icon": "📊", "roles": ["admin", "manager", "user"]},
    {"label": "Data Entry", "icon": "📝", "roles": ["admin", "manager", "user"]},
    {"label": "Project Setup", "icon": "⚙️", "roles": ["admin", "manager"]},
    {"label": "Export Data", "icon": "💾", "roles": ["admin", "manager"]},
    {"label": "Admin Panel", "icon": "👑", "roles": ["admin"]}
]

# Filter menu items based on role
user_role = st.session_state.user.role
filtered_menu = [item["label"] for item in menu_items if user_role in item["roles"]]

# Setup sidebar
menu = setup_sidebar(filtered_menu)

# Page routing
if menu == "Dashboard":
    dashboard.render()
elif menu == "Data Entry":
    data_entry.render()
elif menu == "Project Setup":
    project_setup.render()
elif menu == "Export Data":
    export.render()
elif menu == "Admin Panel":
    admin.render()

# Add logout option
st.sidebar.markdown("---")
if st.sidebar.button("🚪 Logout", use_container_width=True):
    auth.render_logout()