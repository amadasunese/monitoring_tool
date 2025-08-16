import streamlit as st
import html

def safe_text(val):
    """Escape any value for safe display"""
    try:
        return html.escape("" if val is None else str(val), quote=True)
    except Exception:
        return str(val) if val is not None else ""

def apply_global_styles():
    st.set_page_config(
        page_title="M&E Dashboard", 
        layout="wide", 
        page_icon="📊",
        initial_sidebar_state="expanded"
    )

# def apply_global_styling():
#     st.set_page_config(
#         page_title="M&E Dashboard", 
#         layout="wide", 
#         page_icon="📊",
#         initial_sidebar_state="expanded"
#     )

    st.markdown("""
        <style>
            .header { font-size: 24px !important; padding-bottom: 10px; border-bottom: 2px solid #4f8bf9 }
            .metric-card { background-color: #f0f5ff; border-radius: 10px; padding: 15px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }
            .section { padding: 20px; border-radius: 10px; background-color: #ffffff; box-shadow: 0 2px 4px rgba(0,0,0,0.05); margin-bottom: 25px; }
            .stSelectbox, .stTextInput, .stNumberInput, .stDateInput { background-color: #f9f9f9; border-radius: 5px; }
            .stButton>button { background-color: #4f8bf9; color: white; border-radius: 5px; padding: 8px 16px; }
            .stProgress > div > div { background-color: #4f8bf9 !important; }
            .stSuccess { background-color: #e6f7ee !important; color: #0a5c36 !important; }
            .stDataFrame { border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }
            
            .login-container { max-width: 500px; margin: 0 auto; padding-top: 5rem; }
            .auth-card { background-color: #ffffff; padding: 2rem; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }
            .role-badge { 
                padding: 0.2rem 0.5rem; border-radius: 4px; font-size: 0.8rem; 
                display: inline-block; margin-left: 0.5rem; 
            }
            .admin-badge { background-color: #ffdd00; color: #000; }
            .manager-badge { background-color: #4f8bf9; color: #fff; }
            .user-badge { background-color: #28a745; color: #fff; }
                
        </style>
    """, unsafe_allow_html=True)


# def setup_sidebar(menu_items):
#     st.sidebar.image("https://via.placeholder.com/150x40?text=LOGO", width=150)
    
#     # Display user info
#     user = st.session_state.user
#     role_badge = f'<span class="role-badge {user.role}-badge">{user.role.capitalize()}</span>'
#     st.sidebar.markdown(
#         f"<div style='margin-bottom: 1rem;'>"
#         f"<strong>{safe_text(user.full_name or user.username)}</strong>{role_badge}<br>"
#         f"<small>{safe_text(user.email)}</small>"
#         f"</div>", 
#         unsafe_allow_html=True
#     )
    
#     st.sidebar.title("Navigation")
#     return st.sidebar.radio("", menu_items)

# def apply_auth_styles():
#     st.markdown("""
#         <style>
#             div[data-testid="stForm"] { 
#                 border: 1px solid #e0e0e0;
#                 border-radius: 10px;
#                 padding: 2rem;
#             }
#         </style>
#     """, unsafe_allow_html=True)