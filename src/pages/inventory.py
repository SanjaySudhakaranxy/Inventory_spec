import streamlit as st
import pandas as pd
from datetime import datetime

def show_inventory(db_connection):
    st.markdown("## 📦 Inventory Management")
    
    # Search and filter
    col1, col2 = st.columns(2)
    
    with col1:
        search_term = st.text_input("Search products", placeholder="Product name or SKU")
    
    with col2:
        category_filter = st.selectbox("Filter by Category", ["All Categories", "Electronics", "Clothing", "Books"])
    
    # Get products
    try:
        query = "SELECT id, sku, name, category, quantity, unit_price, reorder_level FROM products"
        params = []
        
        if search_term:
            query += " WHERE name LIKE %s OR sku LIKE %s"
            search_pattern = f"%{search_term}%"
            params.extend([search_pattern, search_pattern])
        
        if category_filter != "All Categories":
            if "WHERE" in query:
                query += " AND category = %s"
            else:
                query += " WHERE category = %s"
            params.append(category_filter)
        
        query += " ORDER BY name"
        
        products = db_connection.execute_query(query, params)
        
        if products:
            df = pd.DataFrame(products)
            df['unit_price'] = df['unit_price'].apply(lambda x: f"${x:.2f}")
            
            # Add stock status
            def get_stock_status(row):
                if row['quantity'] == 0:
                    return "🔴 Out of Stock"
                elif row['quantity'] < row['reorder_level']:
                    return "🟡 Low Stock"
                else:
                    return "🟢 In Stock"
            
            df['stock_status'] = df.apply(get_stock_status, axis=1)
            
            st.dataframe(
                df[['sku', 'name', 'category', 'quantity', 'unit_price', 'stock_status']],
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No products found.")
            
    except Exception as e:
        st.error(f"Error loading products: {e}")
    
    # Add new product
    st.markdown("### Add New Product")
    
    with st.form("add_product_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            sku = st.text_input("SKU")
            name = st.text_input("Product Name")
            category = st.selectbox("Category", ["Electronics", "Clothing", "Books", "Home & Garden"])
        
        with col2:
            quantity = st.number_input("Quantity", min_value=0, step=1)
            unit_price = st.number_input("Unit Price ($)", min_value=0.0, step=0.01)
            reorder_level = st.number_input("Reorder Level", min_value=0, step=1)
        
        if st.form_submit_button("Add Product"):
            if sku and name and quantity is not None and unit_price is not None:
                try:
                    insert_query = """
                        INSERT INTO products (sku, name, category, quantity, unit_price, reorder_level, created_at, updated_at)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    """
                    
                    current_time = datetime.now()
                    db_connection.execute_query(
                        insert_query,
                        (sku, name, category, quantity, unit_price, reorder_level, current_time, current_time),
                        fetch=False
                    )
                    
                    st.success(f"Product '{name}' added successfully!")
                    st.rerun()
                    
                except Exception as e:
                    st.error(f"Error adding product: {e}")
            else:
                st.error("Please fill in all required fields.")
