import streamlit as st
from streamlit_option_menu import option_menu
import os
from dotenv import load_dotenv
import sys

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.database.connection import DatabaseConnection
from src.auth.auth_manager import AuthManager
from src.pages.dashboard import show_dashboard
from src.pages.inventory import show_inventory
from src.pages.suppliers import show_suppliers
from src.pages.orders import show_orders
from src.pages.reports import show_reports
from src.pages.settings import show_settings

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Inventory Spec - Management System",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sidebar .sidebar-content {
        background-color: #f0f2f6;
    }
    .metric-card {
        background-color: white;
        padding: 1rem;
        border-radius: 0.5rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
</style>
""", unsafe_allow_html=True)

def main():
    # Initialize database connection
    db_connection = DatabaseConnection()
    
    # Initialize authentication
    auth_manager = AuthManager(db_connection)
    
    # Check if user is authenticated
    if not auth_manager.is_authenticated():
        auth_manager.show_login()
        return
    
    # Main application
    st.markdown('<h1 class="main-header">📦 Inventory Spec</h1>', unsafe_allow_html=True)
    
    # Sidebar navigation
    with st.sidebar:
        st.markdown("### Navigation")
        
        selected = option_menu(
            menu_title=None,
            options=["Dashboard", "Inventory", "Suppliers", "Orders", "Reports", "Settings"],
            icons=["house", "box", "truck", "cart", "chart-bar", "gear"],
            menu_icon="cast",
            default_index=0,
        )
        
        st.markdown("---")
        st.markdown(f"**User:** {auth_manager.get_current_user()}")
        
        if st.button("Logout"):
            auth_manager.logout()
            st.rerun()
    
    # Main content area
    if selected == "Dashboard":
        show_dashboard(db_connection)
    elif selected == "Inventory":
        show_inventory(db_connection)
    elif selected == "Suppliers":
        show_suppliers(db_connection)
    elif selected == "Orders":
        show_orders(db_connection)
    elif selected == "Reports":
        show_reports(db_connection)
    elif selected == "Settings":
        show_settings(db_connection)

if __name__ == "__main__":
    main()
