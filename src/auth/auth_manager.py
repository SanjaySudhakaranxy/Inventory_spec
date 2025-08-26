import streamlit as st
import hashlib
import logging
from datetime import datetime, timedelta

class AuthManager:
    def __init__(self, db_connection):
        self.db_connection = db_connection
        self.session_key = "inventory_auth"
    
    def hash_password(self, password):
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def verify_user(self, username, password):
        """Verify user credentials against database"""
        try:
            hashed_password = self.hash_password(password)
            query = """
                SELECT id, username, role, email, is_active 
                FROM users 
                WHERE username = %s AND password_hash = %s AND is_active = 1
            """
            result = self.db_connection.execute_query(query, (username, hashed_password))
            
            if result:
                return result[0]
            return None
            
        except Exception as e:
            logging.error(f"Authentication error: {e}")
            return None
    
    def is_authenticated(self):
        """Check if user is currently authenticated"""
        if self.session_key in st.session_state:
            session_data = st.session_state[self.session_key]
            if session_data and 'expires_at' in session_data:
                if datetime.now() < session_data['expires_at']:
                    return True
                else:
                    # Session expired, clear it
                    self.logout()
        return False
    
    def login(self, username, password):
        """Authenticate user and create session"""
        user = self.verify_user(username, password)
        if user:
            # Create session
            session_data = {
                'user_id': user['id'],
                'username': user['username'],
                'role': user['role'],
                'email': user['email'],
                'login_time': datetime.now(),
                'expires_at': datetime.now() + timedelta(hours=8)  # 8 hour session
            }
            st.session_state[self.session_key] = session_data
            return True
        return False
    
    def logout(self):
        """Clear user session"""
        if self.session_key in st.session_state:
            del st.session_state[self.session_key]
    
    def get_current_user(self):
        """Get current authenticated user info"""
        if self.is_authenticated():
            return st.session_state[self.session_key]['username']
        return None
    
    def get_current_role(self):
        """Get current user role"""
        if self.is_authenticated():
            return st.session_state[self.session_key]['role']
        return None
    
    def has_permission(self, required_role):
        """Check if current user has required role"""
        current_role = self.get_current_role()
        if not current_role:
            return False
        
        # Role hierarchy: admin > manager > user
        role_hierarchy = {
            'user': 1,
            'manager': 2,
            'admin': 3
        }
        
        current_level = role_hierarchy.get(current_role, 0)
        required_level = role_hierarchy.get(required_role, 0)
        
        return current_level >= required_level
    
    def show_login(self):
        """Display login form"""
        st.markdown("## 🔐 Login")
        st.markdown("Please authenticate to access the inventory system.")
        
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submit_button = st.form_submit_button("Login")
            
            if submit_button:
                if username and password:
                    if self.login(username, password):
                        st.success("Login successful! Redirecting...")
                        st.rerun()
                    else:
                        st.error("Invalid username or password")
                else:
                    st.warning("Please enter both username and password")
        
        # Show demo credentials
        with st.expander("Demo Credentials"):
            st.markdown("""
            **Default Admin User:**
            - Username: `admin`
            - Password: `admin123`
            
            **Default Manager User:**
            - Username: `manager`
            - Password: `manager123`
            
            **Default User:**
            - Username: `user`
            - Password: `user123`
            """)
