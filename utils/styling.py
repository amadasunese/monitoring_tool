import streamlit as st
from utils.helpers import safe_text

def apply_global_styling():
    st.set_page_config(
        page_title="M&E Dashboard", 
        layout="wide", 
        page_icon="📊",
        initial_sidebar_state="expanded"
    )
    
    st.markdown("""
        <style>
            .header { 
                font-size: 24px !important; 
                padding-bottom: 10px; 
                border-bottom: 2px solid #4f8bf9;
                margin-bottom: 1.5rem;
            }
            .metric-card { 
                background-color: #f0f5ff; 
                border-radius: 10px; 
                padding: 15px; 
                box-shadow: 0 4px 6px rgba(0,0,0,0.1); 
                margin-bottom: 1rem;
            }
            .section { 
                padding: 20px; 
                border-radius: 10px; 
                background-color: #ffffff; 
                box-shadow: 0 2px 4px rgba(0,0,0,0.05); 
                margin-bottom: 25px; 
            }
            .stSelectbox, .stTextInput, .stNumberInput, .stDateInput { 
                background-color: #f9f9f9; 
                border-radius: 5px; 
            }
            .stButton>button { 
                background-color: #4f8bf9; 
                color: white; 
                border-radius: 5px; 
                padding: 8px 16px; 
                width: 100%;
            }
            .stProgress > div > div { 
                background-color: #4f8bf9 !important; 
            }
            .stSuccess { 
                background-color: #e6f7ee !important; 
                color: #0a5c36 !important; 
            }
            .stDataFrame { 
                border-radius: 8px; 
                box-shadow: 0 2px 4px rgba(0,0,0,0.05); 
            }
            /* Login page specific */
            .login-container {
                max-width: 500px;
                margin: 0 auto;
                padding-top: 3rem;
            }
            .login-card {
                padding: 2rem;
                border-radius: 10px;
                box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                background-color: white;
            }
            /* Logout button */
            .logout-btn button {
                background-color: #ff4b4b !important;
            }
        </style>
    """, unsafe_allow_html=True)

def setup_sidebar(menu_items):
    st.sidebar.image("https://via.placeholder.com/150x40?text=LOGO", width=150)
    
    # Display user info
    user = st.session_state.user
    if user:
        role_badge = f'<span style="background-color: #4f8bf9; color: white; padding: 0.2rem 0.5rem; border-radius: 4px; font-size: 0.8rem;">{user.role.capitalize()}</span>'
        st.sidebar.markdown(
            f"<div style='margin-bottom: 1rem; padding: 0.5rem; background-color: #f0f5ff; border-radius: 8px;'>"
            f"<strong>{safe_text(user.full_name or user.username)}</strong> {role_badge}<br>"
            f"<small>{safe_text(user.email)}</small>"
            f"</div>", 
            unsafe_allow_html=True
        )
    
    st.sidebar.title("Navigation")
    return st.sidebar.radio("", menu_items)