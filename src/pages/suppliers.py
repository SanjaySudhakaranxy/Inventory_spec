import streamlit as st
import pandas as pd
from datetime import datetime

def show_suppliers(db_connection):
    st.markdown("## 🚚 Suppliers Management")
    
    # Search suppliers
    search_term = st.text_input("Search suppliers", placeholder="Supplier name or contact")
    
    # Get suppliers
    try:
        query = "SELECT id, name, contact_person, email, phone, address, created_at FROM suppliers"
        params = []
        
        if search_term:
            query += " WHERE name LIKE %s OR contact_person LIKE %s OR email LIKE %s"
            search_pattern = f"%{search_term}%"
            params.extend([search_pattern, search_pattern, search_pattern])
        
        query += " ORDER BY name"
        
        suppliers = db_connection.execute_query(query, params)
        
        if suppliers:
            df = pd.DataFrame(suppliers)
            df['created_at'] = pd.to_datetime(df['created_at']).dt.strftime('%Y-%m-%d')
            
            st.dataframe(
                df[['name', 'contact_person', 'email', 'phone', 'address', 'created_at']],
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No suppliers found.")
            
    except Exception as e:
        st.error(f"Error loading suppliers: {e}")
    
    # Add new supplier
    st.markdown("### Add New Supplier")
    
    with st.form("add_supplier_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("Supplier Name")
            contact_person = st.text_input("Contact Person")
            email = st.text_input("Email")
        
        with col2:
            phone = st.text_input("Phone")
            address = st.text_area("Address")
        
        if st.form_submit_button("Add Supplier"):
            if name and contact_person:
                try:
                    insert_query = """
                        INSERT INTO suppliers (name, contact_person, email, phone, address, created_at)
                        VALUES (%s, %s, %s, %s, %s, %s)
                    """
                    
                    current_time = datetime.now()
                    db_connection.execute_query(
                        insert_query,
                        (name, contact_person, email, phone, address, current_time),
                        fetch=False
                    )
                    
                    st.success(f"Supplier '{name}' added successfully!")
                    st.rerun()
                    
                except Exception as e:
                    st.error(f"Error adding supplier: {e}")
            else:
                st.error("Please fill in supplier name and contact person.")
