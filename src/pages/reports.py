import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta

def show_reports(db_connection):
    st.markdown("## 📊 Reports & Analytics")
    
    # Report type selector
    report_type = st.selectbox(
        "Select Report Type",
        ["Inventory Summary", "Low Stock Report", "Category Analysis", "Supplier Performance", "Export Data"]
    )
    
    if report_type == "Inventory Summary":
        show_inventory_summary(db_connection)
    elif report_type == "Low Stock Report":
        show_low_stock_report(db_connection)
    elif report_type == "Category Analysis":
        show_category_analysis(db_connection)
    elif report_type == "Supplier Performance":
        show_supplier_performance(db_connection)
    elif report_type == "Export Data":
        show_export_options(db_connection)

def show_inventory_summary(db_connection):
    st.markdown("### 📈 Inventory Summary")
    
    try:
        # Get summary statistics
        total_products = db_connection.execute_query("SELECT COUNT(*) as count FROM products")[0]['count']
        total_value = db_connection.execute_query("SELECT SUM(quantity * unit_price) as total FROM products WHERE quantity > 0")[0]['total'] or 0
        low_stock_count = db_connection.execute_query("SELECT COUNT(*) as count FROM products WHERE quantity < reorder_level")[0]['count']
        out_of_stock = db_connection.execute_query("SELECT COUNT(*) as count FROM products WHERE quantity = 0")[0]['count']
        
        # Display metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Products", total_products)
        
        with col2:
            st.metric("Total Value", f"${total_value:,.2f}")
        
        with col3:
            st.metric("Low Stock Items", low_stock_count, delta_color="inverse")
        
        with col4:
            st.metric("Out of Stock", out_of_stock, delta_color="inverse")
        
        # Top products by value
        st.markdown("### Top Products by Value")
        top_products = db_connection.execute_query("""
            SELECT name, category, quantity, unit_price, (quantity * unit_price) as total_value
            FROM products 
            WHERE quantity > 0
            ORDER BY total_value DESC 
            LIMIT 10
        """)
        
        if top_products:
            df_top = pd.DataFrame(top_products)
            df_top['total_value'] = df_top['total_value'].apply(lambda x: f"${x:,.2f}")
            df_top['unit_price'] = df_top['unit_price'].apply(lambda x: f"${x:.2f}")
            
            st.dataframe(df_top, use_container_width=True, hide_index=True)
        
    except Exception as e:
        st.error(f"Error generating inventory summary: {e}")

def show_low_stock_report(db_connection):
    st.markdown("### 🟡 Low Stock Report")
    
    try:
        low_stock_products = db_connection.execute_query("""
            SELECT p.name, p.sku, p.category, p.quantity, p.reorder_level, p.unit_price,
                   s.name as supplier_name
            FROM products p
            LEFT JOIN suppliers s ON p.supplier_id = s.id
            WHERE p.quantity <= p.reorder_level
            ORDER BY p.quantity ASC
        """)
        
        if low_stock_products:
            df_low = pd.DataFrame(low_stock_products)
            df_low['unit_price'] = df_low['unit_price'].apply(lambda x: f"${x:.2f}")
            
            st.dataframe(df_low, use_container_width=True, hide_index=True)
            
            # Export low stock report
            csv_data = df_low.to_csv(index=False)
            st.download_button(
                label="📥 Download Low Stock Report (CSV)",
                data=csv_data,
                file_name=f"low_stock_report_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )
        else:
            st.success("No low stock items found!")
            
    except Exception as e:
        st.error(f"Error generating low stock report: {e}")

def show_category_analysis(db_connection):
    st.markdown("### 📊 Category Analysis")
    
    try:
        # Products by category
        category_data = db_connection.execute_query("""
            SELECT 
                category,
                COUNT(*) as product_count,
                SUM(quantity) as total_quantity,
                SUM(quantity * unit_price) as total_value,
                AVG(unit_price) as avg_price
            FROM products 
            GROUP BY category 
            ORDER BY total_value DESC
        """)
        
        if category_data:
            df_cat = pd.DataFrame(category_data)
            df_cat['total_value'] = df_cat['total_value'].apply(lambda x: f"${x:,.2f}")
            df_cat['avg_price'] = df_cat['avg_price'].apply(lambda x: f"${x:.2f}")
            
            st.dataframe(df_cat, use_container_width=True, hide_index=True)
            
            # Category chart
            fig = px.bar(
                df_cat, 
                x='category', 
                y='total_value',
                title="Total Value by Category",
                labels={'total_value': 'Total Value ($)', 'category': 'Category'}
            )
            st.plotly_chart(fig, use_container_width=True)
        
    except Exception as e:
        st.error(f"Error generating category analysis: {e}")

def show_supplier_performance(db_connection):
    st.markdown("### 🚚 Supplier Performance")
    
    try:
        supplier_data = db_connection.execute_query("""
            SELECT 
                s.name,
                COUNT(o.id) as order_count,
                SUM(o.total_amount) as total_spent,
                AVG(o.total_amount) as avg_order_value
            FROM suppliers s
            LEFT JOIN orders o ON s.id = o.supplier_id
            GROUP BY s.id, s.name
            ORDER BY total_spent DESC
        """)
        
        if supplier_data:
            df_sup = pd.DataFrame(supplier_data)
            df_sup['total_spent'] = df_sup['total_spent'].apply(lambda x: f"${x:,.2f}" if x else "$0.00")
            df_sup['avg_order_value'] = df_sup['avg_order_value'].apply(lambda x: f"${x:,.2f}" if x else "$0.00")
            
            st.dataframe(df_sup, use_container_width=True, hide_index=True)
        
    except Exception as e:
        st.error(f"Error generating supplier performance report: {e}")

def show_export_options(db_connection):
    st.markdown("### 📤 Export Data")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Export Products**")
        if st.button("Export All Products"):
            try:
                products = db_connection.execute_query("SELECT * FROM products")
                if products:
                    df_products = pd.DataFrame(products)
                    csv_data = df_products.to_csv(index=False)
                    st.download_button(
                        label="📥 Download Products (CSV)",
                        data=csv_data,
                        file_name=f"products_export_{datetime.now().strftime('%Y%m%d')}.csv",
                        mime="text/csv"
                    )
                else:
                    st.warning("No products to export")
            except Exception as e:
                st.error(f"Error exporting products: {e}")
    
    with col2:
        st.markdown("**Export Orders**")
        if st.button("Export All Orders"):
            try:
                orders = db_connection.execute_query("""
                    SELECT o.*, s.name as supplier_name
                    FROM orders o
                    JOIN suppliers s ON o.supplier_id = s.id
                """)
                if orders:
                    df_orders = pd.DataFrame(orders)
                    csv_data = df_orders.to_csv(index=False)
                    st.download_button(
                        label="📥 Download Orders (CSV)",
                        data=csv_data,
                        file_name=f"orders_export_{datetime.now().strftime('%Y%m%d')}.csv",
                        mime="text/csv"
                    )
                else:
                    st.warning("No orders to export")
            except Exception as e:
                st.error(f"Error exporting orders: {e}")
