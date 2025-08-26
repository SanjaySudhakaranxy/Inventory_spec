import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta

def show_dashboard(db_connection):
    st.markdown("## 📊 Dashboard")
    st.markdown("Welcome to your inventory management dashboard!")
    
    # Get dashboard metrics
    try:
        # Total products
        total_products = db_connection.execute_query("SELECT COUNT(*) as count FROM products")[0]['count']
        
        # Low stock products (quantity < 10)
        low_stock = db_connection.execute_query("SELECT COUNT(*) as count FROM products WHERE quantity < 10")[0]['count']
        
        # Total suppliers
        total_suppliers = db_connection.execute_query("SELECT COUNT(*) as count FROM suppliers")[0]['count']
        
        # Recent orders
        recent_orders = db_connection.execute_query("SELECT COUNT(*) as count FROM orders WHERE created_at >= DATE_SUB(NOW(), INTERVAL 7 DAY)")[0]['count']
        
        # Total inventory value
        inventory_value = db_connection.execute_query("""
            SELECT SUM(quantity * unit_price) as total_value 
            FROM products 
            WHERE quantity > 0
        """)[0]['total_value'] or 0
        
    except Exception as e:
        st.error(f"Error loading dashboard data: {e}")
        return
    
    # Display metrics in columns
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="Total Products",
            value=total_products,
            delta=None
        )
    
    with col2:
        st.metric(
            label="Low Stock Items",
            value=low_stock,
            delta=None,
            delta_color="inverse"
        )
    
    with col3:
        st.metric(
            label="Active Suppliers",
            value=total_suppliers,
            delta=None
        )
    
    with col4:
        st.metric(
            label="Recent Orders (7d)",
            value=recent_orders,
            delta=None
        )
    
    # Inventory value
    st.markdown("### 💰 Inventory Value")
    st.markdown(f"**Total Inventory Value: ${inventory_value:,.2f}**")
    
    # Charts section
    st.markdown("### 📈 Analytics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Product categories chart
        try:
            category_data = db_connection.execute_query("""
                SELECT category, COUNT(*) as count 
                FROM products 
                GROUP BY category 
                ORDER BY count DESC
            """)
            
            if category_data:
                df_categories = pd.DataFrame(category_data)
                fig_categories = px.pie(
                    df_categories, 
                    values='count', 
                    names='category',
                    title="Products by Category"
                )
                st.plotly_chart(fig_categories, use_container_width=True)
        except Exception as e:
            st.warning("Could not load category chart")
    
    with col2:
        # Stock levels chart
        try:
            stock_data = db_connection.execute_query("""
                SELECT 
                    CASE 
                        WHEN quantity = 0 THEN 'Out of Stock'
                        WHEN quantity < 10 THEN 'Low Stock'
                        WHEN quantity < 50 THEN 'Medium Stock'
                        ELSE 'High Stock'
                    END as stock_level,
                    COUNT(*) as count
                FROM products 
                GROUP BY stock_level
            """)
            
            if stock_data:
                df_stock = pd.DataFrame(stock_data)
                fig_stock = px.bar(
                    df_stock,
                    x='stock_level',
                    y='count',
                    title="Stock Levels Distribution",
                    color='stock_level'
                )
                st.plotly_chart(fig_stock, use_container_width=True)
        except Exception as e:
            st.warning("Could not load stock levels chart")
    
    # Recent activity
    st.markdown("### 🔄 Recent Activity")
    
    try:
        recent_activity = db_connection.execute_query("""
            SELECT 
                'Order' as type,
                o.id,
                o.order_number,
                o.status,
                o.created_at,
                s.name as supplier_name
            FROM orders o
            JOIN suppliers s ON o.supplier_id = s.id
            ORDER BY o.created_at DESC
            LIMIT 10
        """)
        
        if recent_activity:
            df_activity = pd.DataFrame(recent_activity)
            df_activity['created_at'] = pd.to_datetime(df_activity['created_at'])
            df_activity['created_at'] = df_activity['created_at'].dt.strftime('%Y-%m-%d %H:%M')
            
            st.dataframe(
                df_activity[['type', 'order_number', 'status', 'supplier_name', 'created_at']],
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No recent activity to display")
            
    except Exception as e:
        st.warning("Could not load recent activity")
    
    # Quick actions
    st.markdown("### ⚡ Quick Actions")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("➕ Add New Product", use_container_width=True):
            st.switch_page("src/pages/inventory.py")
    
    with col2:
        if st.button("📋 Create Order", use_container_width=True):
            st.switch_page("src/pages/orders.py")
    
    with col3:
        if st.button("📊 Generate Report", use_container_width=True):
            st.switch_page("src/pages/reports.py")
