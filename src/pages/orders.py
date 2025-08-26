import streamlit as st
import pandas as pd
from datetime import datetime

def show_orders(db_connection):
    st.markdown("## 📋 Orders Management")
    
    # Search orders
    col1, col2 = st.columns(2)
    
    with col1:
        search_term = st.text_input("Search orders", placeholder="Order number or supplier")
    
    with col2:
        status_filter = st.selectbox("Filter by Status", ["All", "Pending", "Confirmed", "Shipped", "Delivered", "Cancelled"])
    
    # Get orders
    try:
        query = """
            SELECT o.id, o.order_number, o.status, o.total_amount, o.created_at,
                   s.name as supplier_name
            FROM orders o
            JOIN suppliers s ON o.supplier_id = s.id
        """
        params = []
        
        if search_term:
            query += " WHERE o.order_number LIKE %s OR s.name LIKE %s"
            search_pattern = f"%{search_term}%"
            params.extend([search_pattern, search_pattern])
        
        if status_filter != "All":
            if "WHERE" in query:
                query += " AND o.status = %s"
            else:
                query += " WHERE o.status = %s"
            params.append(status_filter)
        
        query += " ORDER BY o.created_at DESC"
        
        orders = db_connection.execute_query(query, params)
        
        if orders:
            df = pd.DataFrame(orders)
            df['total_amount'] = df['total_amount'].apply(lambda x: f"${x:.2f}")
            df['created_at'] = pd.to_datetime(df['created_at']).dt.strftime('%Y-%m-%d')
            
            st.dataframe(
                df[['order_number', 'supplier_name', 'status', 'total_amount', 'created_at']],
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No orders found.")
            
    except Exception as e:
        st.error(f"Error loading orders: {e}")
    
    # Create new order
    st.markdown("### Create New Order")
    
    with st.form("create_order_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            # Get suppliers for dropdown
            suppliers = db_connection.execute_query("SELECT id, name FROM suppliers ORDER BY name")
            supplier_options = {sup['name']: sup['id'] for sup in suppliers} if suppliers else {}
            
            if supplier_options:
                supplier_name = st.selectbox("Supplier", list(supplier_options.keys()))
                supplier_id = supplier_options[supplier_name]
            else:
                st.warning("No suppliers available. Please add suppliers first.")
                supplier_id = None
            
            order_number = st.text_input("Order Number", value=f"ORD-{datetime.now().strftime('%Y%m%d')}-001")
        
        with col2:
            status = st.selectbox("Status", ["Pending", "Confirmed", "Shipped", "Delivered", "Cancelled"])
            total_amount = st.number_input("Total Amount ($)", min_value=0.0, step=0.01)
        
        if st.form_submit_button("Create Order"):
            if supplier_id and order_number:
                try:
                    insert_query = """
                        INSERT INTO orders (order_number, supplier_id, status, total_amount, created_at)
                        VALUES (%s, %s, %s, %s, %s)
                    """
                    
                    current_time = datetime.now()
                    db_connection.execute_query(
                        insert_query,
                        (order_number, supplier_id, status, total_amount, current_time),
                        fetch=False
                    )
                    
                    st.success(f"Order '{order_number}' created successfully!")
                    st.rerun()
                    
                except Exception as e:
                    st.error(f"Error creating order: {e}")
            else:
                st.error("Please select a supplier and enter order number.")
