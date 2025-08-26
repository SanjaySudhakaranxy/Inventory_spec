import streamlit as st
import pandas as pd
from datetime import datetime

def show_settings(db_connection):
    st.markdown("## ⚙️ Settings")
    
    # Tabs for different settings
    tab1, tab2, tab3 = st.tabs(["🔧 System Settings", "👥 User Management", "🗄️ Database"])
    
    with tab1:
        show_system_settings(db_connection)
    
    with tab2:
        show_user_management(db_connection)
    
    with tab3:
        show_database_settings(db_connection)

def show_system_settings(db_connection):
    st.markdown("### System Configuration")
    
    # Company information
    st.markdown("**Company Information**")
    company_name = st.text_input("Company Name", value="Inventory Spec")
    company_address = st.text_area("Company Address", value="123 Business St, City, State 12345")
    
    # System preferences
    st.markdown("**System Preferences**")
    default_currency = st.selectbox("Default Currency", ["USD", "EUR", "GBP", "CAD"], index=0)
    date_format = st.selectbox("Date Format", ["YYYY-MM-DD", "MM/DD/YYYY", "DD/MM/YYYY"], index=0)
    timezone = st.selectbox("Timezone", ["UTC", "EST", "PST", "GMT"], index=0)
    
    # Notification settings
    st.markdown("**Notification Settings**")
    email_notifications = st.checkbox("Enable Email Notifications", value=True)
    low_stock_alerts = st.checkbox("Low Stock Alerts", value=True)
    order_status_updates = st.checkbox("Order Status Updates", value=True)
    
    if st.button("Save System Settings"):
        st.success("System settings saved successfully!")
        # Here you would typically save to database or config file

def show_user_management(db_connection):
    st.markdown("### User Management")
    
    # Add new user
    st.markdown("**Add New User**")
    
    with st.form("add_user_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            username = st.text_input("Username")
            email = st.text_input("Email")
            role = st.selectbox("Role", ["user", "manager", "admin"])
        
        with col2:
            password = st.text_input("Password", type="password")
            confirm_password = st.text_input("Confirm Password", type="password")
            is_active = st.checkbox("Active", value=True)
        
        if st.form_submit_button("Add User"):
            if username and email and password and password == confirm_password:
                try:
                    # Hash password (using simple hash for demo)
                    import hashlib
                    password_hash = hashlib.sha256(password.encode()).hexdigest()
                    
                    insert_query = """
                        INSERT INTO users (username, email, password_hash, role, is_active, created_at)
                        VALUES (%s, %s, %s, %s, %s, %s)
                    """
                    
                    current_time = datetime.now()
                    db_connection.execute_query(
                        insert_query,
                        (username, email, password_hash, role, is_active, current_time),
                        fetch=False
                    )
                    
                    st.success(f"User '{username}' added successfully!")
                    st.rerun()
                    
                except Exception as e:
                    st.error(f"Error adding user: {e}")
            else:
                st.error("Please fill in all fields and ensure passwords match.")
    
    # User list
    st.markdown("**Current Users**")
    
    try:
        users = db_connection.execute_query("SELECT id, username, email, role, is_active, created_at FROM users ORDER BY username")
        
        if users:
            df_users = pd.DataFrame(users)
            df_users['created_at'] = pd.to_datetime(df_users['created_at']).dt.strftime('%Y-%m-%d')
            df_users['is_active'] = df_users['is_active'].apply(lambda x: "✅ Active" if x else "❌ Inactive")
            
            st.dataframe(
                df_users[['username', 'email', 'role', 'is_active', 'created_at']],
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No users found.")
            
    except Exception as e:
        st.error(f"Error loading users: {e}")

def show_database_settings(db_connection):
    st.markdown("### Database Configuration")
    
    # Database connection status
    st.markdown("**Connection Status**")
    
    if db_connection.test_connection():
        st.success("✅ Database connection successful")
    else:
        st.error("❌ Database connection failed")
    
    # Database info
    try:
        # Get database size info
        db_info = db_connection.execute_query("""
            SELECT 
                table_schema as database_name,
                ROUND(SUM(data_length + index_length) / 1024 / 1024, 2) AS 'database_size_mb'
            FROM information_schema.tables 
            WHERE table_schema = DATABASE()
            GROUP BY table_schema
        """)
        
        if db_info:
            db_size = db_info[0]['database_size_mb']
            st.metric("Database Size", f"{db_size} MB")
        
        # Table information
        tables = db_connection.execute_query("""
            SELECT 
                table_name,
                table_rows,
                ROUND(((data_length + index_length) / 1024 / 1024), 2) AS 'table_size_mb'
            FROM information_schema.tables 
            WHERE table_schema = DATABASE()
            ORDER BY (data_length + index_length) DESC
        """)
        
        if tables:
            st.markdown("**Table Information**")
            df_tables = pd.DataFrame(tables)
            df_tables['table_size_mb'] = df_tables['table_size_mb'].apply(lambda x: f"{x} MB")
            
            st.dataframe(
                df_tables,
                use_container_width=True,
                hide_index=True
            )
        
    except Exception as e:
        st.warning(f"Could not retrieve database information: {e}")
    
    # Database actions
    st.markdown("**Database Actions**")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🔄 Test Connection"):
            if db_connection.test_connection():
                st.success("Connection test successful!")
            else:
                st.error("Connection test failed!")
    
    with col2:
        if st.button("📊 Refresh Statistics"):
            st.rerun()
    
    # Backup information
    st.markdown("**Backup & Maintenance**")
    st.info("""
    **Database Backup Recommendations:**
    - Perform daily backups during low-usage hours
    - Store backups in multiple locations
    - Test backup restoration regularly
    - Monitor database performance and optimize queries
    """)
