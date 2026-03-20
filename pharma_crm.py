# pharma_crm.py - Your Preferred Home Screen with Reminder System
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime
import hashlib
import os
from streamlit_option_menu import option_menu
import sqlite3
import time

# ============= YOUR COMPANY DETAILS =============
COMPANY_NAME = "Aditeya Pharmaceuticals"
COMPANY_ADDRESS = "Your Address Here, City - 000000"
COMPANY_PHONE = "+91 98765 43210"
COMPANY_EMAIL = "contact@aditeya.com"
PRICE_PER_UNIT = 150

# Your products
PRODUCTS = ["Paracetamol 500mg", "Amoxicillin 250mg", "Vitamin C 1000mg", "Cetirizine 10mg", "Omeprazole 20mg"]

# Your brand colors
PRIMARY_COLOR = "#00A86B"
SECONDARY_COLOR = "#2ECC71"

# Page configuration
st.set_page_config(
    page_title=f"{COMPANY_NAME} CRM",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS with your brand colors
st.markdown(f"""
<style>
    /* Your brand colors */
    .stButton > button {{
        background-color: {PRIMARY_COLOR};
        color: white;
        border-radius: 10px;
        padding: 10px 20px;
        font-weight: bold;
        border: none;
        transition: all 0.3s ease;
    }}
    .stButton > button:hover {{
        background-color: {SECONDARY_COLOR};
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(0,168,107,0.3);
    }}
    
    /* Gradient cards with your colors */
    .css-1r6slb0, div[data-testid="stMetricValue"] {{
        background: linear-gradient(135deg, {PRIMARY_COLOR} 0%, {SECONDARY_COLOR} 100%);
        color: white;
        border-radius: 15px;
        padding: 20px;
    }}
    
    /* Company header */
    .company-header {{
        background: linear-gradient(135deg, {PRIMARY_COLOR} 0%, {SECONDARY_COLOR} 100%);
        padding: 20px;
        border-radius: 15px;
        color: white;
        text-align: center;
        margin-bottom: 20px;
    }}
    
    /* Metric cards */
    div[data-testid="stMetricLabel"] {{
        color: {PRIMARY_COLOR};
        font-weight: 600;
    }}
    
    /* Sidebar styling */
    .css-1d391kg {{
        background: linear-gradient(180deg, #ffffff 0%, #f8f9fa 100%);
    }}
    
    /* Success messages */
    .stSuccess {{
        background-color: {PRIMARY_COLOR}20;
        color: {PRIMARY_COLOR};
    }}
    
    /* Reminder cards */
    .reminder-card {{
        background: white;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        margin: 10px 0;
        border-left: 5px solid {PRIMARY_COLOR};
    }}
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'username' not in st.session_state:
    st.session_state.username = ''
if 'role' not in st.session_state:
    st.session_state.role = ''
if 'page' not in st.session_state:
    st.session_state.page = 'login'

# Database setup
def init_database():
    conn = sqlite3.connect('pharma.db')
    c = conn.cursor()
    
    # Create users table
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  username TEXT UNIQUE,
                  password TEXT,
                  role TEXT)''')
    
    # Create customers table
    c.execute('''CREATE TABLE IF NOT EXISTS customers
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  name TEXT,
                  phone TEXT,
                  email TEXT,
                  city TEXT,
                  product TEXT,
                  monthly_req INTEGER,
                  gst_number TEXT,
                  prescription_required TEXT,
                  delivery_frequency TEXT,
                  special_notes TEXT,
                  status TEXT,
                  joined_date TEXT)''')
    
    # Create orders table
    c.execute('''CREATE TABLE IF NOT EXISTS orders
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  order_id TEXT,
                  customer_name TEXT,
                  product TEXT,
                  quantity INTEGER,
                  amount REAL,
                  payment_status TEXT,
                  order_date TEXT,
                  delivery_address TEXT,
                  gst_number TEXT,
                  notes TEXT)''')
    
    # Create reminder log table
    c.execute('''CREATE TABLE IF NOT EXISTS reminder_log
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  reminder_date TEXT,
                  customer_name TEXT,
                  product TEXT,
                  phone TEXT,
                  status TEXT)''')
    
    # Create default admin user
    c.execute("SELECT * FROM users WHERE username='admin'")
    if not c.fetchone():
        password = hashlib.sha256('admin123'.encode()).hexdigest()
        c.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                 ('admin', password, 'admin'))
        
        password2 = hashlib.sha256('partner123'.encode()).hexdigest()
        c.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                 ('partner', password2, 'editor'))
    
    conn.commit()
    conn.close()

init_database()

# Login function
def check_login(username, password):
    conn = sqlite3.connect('pharma.db')
    c = conn.cursor()
    hashed = hashlib.sha256(password.encode()).hexdigest()
    c.execute("SELECT role FROM users WHERE username=? AND password=?", (username, hashed))
    result = c.fetchone()
    conn.close()
    return result

# ============= LOGIN PAGE =============
def login_page():
    st.markdown(f"""
    <div class='company-header'>
        <h1>🏥 {COMPANY_NAME}</h1>
        <p>{COMPANY_ADDRESS}</p>
        <p>📞 {COMPANY_PHONE} | ✉️ {COMPANY_EMAIL}</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<h2 style='text-align: center; color: #333;'>Business Management System</h2>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        with st.form("login_form"):
            st.markdown("### 🔐 Login to Dashboard")
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Login", use_container_width=True)
            
            if submitted:
                result = check_login(username, password)
                if result:
                    st.session_state.logged_in = True
                    st.session_state.username = username
                    st.session_state.role = result[0]
                    st.session_state.page = 'main'
                    st.rerun()
                else:
                    st.error("Invalid username or password")
        
        st.markdown("---")
        st.markdown("**Demo Credentials:**")
        st.markdown("Admin: admin / admin123")
        st.markdown("Partner: partner / partner123")

# ============= DASHBOARD =============
def dashboard_page():
    st.header("📊 Dashboard")
    
    conn = sqlite3.connect('pharma.db')
    orders_df = pd.read_sql_query("SELECT * FROM orders", conn)
    customers_df = pd.read_sql_query("SELECT * FROM customers", conn)
    conn.close()
    
    # Welcome message
    st.markdown(f"""
    <div style='background: linear-gradient(135deg, {PRIMARY_COLOR}20, {SECONDARY_COLOR}20); 
                padding: 20px; border-radius: 15px; margin-bottom: 20px;'>
        <h3>Welcome back, {st.session_state.username}! 👋</h3>
        <p>Today is {datetime.now().strftime('%A, %B %d, %Y')}</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Customers", len(customers_df))
    with col2:
        st.metric("Total Orders", len(orders_df))
    with col3:
        if not orders_df.empty:
            st.metric("Total Revenue", f"₹{orders_df['amount'].sum():,.0f}")
        else:
            st.metric("Total Revenue", "₹0")
    with col4:
        if not customers_df.empty:
            st.metric("Active Products", customers_df['product'].nunique())
        else:
            st.metric("Active Products", "0")
    
    # Quick actions
    st.subheader("⚡ Quick Actions")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        if st.button("➕ Add Customer", use_container_width=True):
            st.session_state.page = 'customers'
    with col2:
        if st.button("📦 New Order", use_container_width=True):
            st.session_state.page = 'orders'
    with col3:
        if st.button("📊 View Reports", use_container_width=True):
            st.session_state.page = 'reports'
    with col4:
        if st.button("📱 Send Reminders", use_container_width=True):
            st.session_state.page = 'reminders'

# ============= CUSTOMER MANAGEMENT =============
def customer_page():
    st.header("👥 Customer Management")
    
    with st.expander("➕ Add New Customer", expanded=False):
        with st.form("customer_form"):
            st.markdown("**Basic Information**")
            col1, col2 = st.columns(2)
            with col1:
                name = st.text_input("Customer Name*")
                phone = st.text_input("Phone Number*")
                email = st.text_input("Email")
            with col2:
                city = st.text_input("City*")
                product = st.selectbox("Product", PRODUCTS)
                monthly_req = st.number_input("Monthly Requirement (units)", min_value=0)
            
            st.markdown("**Additional Information**")
            col3, col4 = st.columns(2)
            with col3:
                gst_number = st.text_input("GST Number (optional)")
                prescription_required = st.selectbox("Prescription Required?", ["Yes", "No"])
            with col4:
                delivery_frequency = st.selectbox("Delivery Frequency", ["Monthly", "Weekly", "Quarterly", "As needed"])
                special_notes = st.text_area("Special Notes/Instructions", height=100)
            
            submitted = st.form_submit_button("💾 Save Customer")
            
            if submitted and name and phone and city:
                conn = sqlite3.connect('pharma.db')
                c = conn.cursor()
                c.execute('''INSERT INTO customers 
                           (name, phone, email, city, product, monthly_req, 
                            gst_number, prescription_required, delivery_frequency, special_notes,
                            status, joined_date)
                           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                           (name, phone, email, city, product, monthly_req, 
                            gst_number, prescription_required, delivery_frequency, special_notes,
                            'Active', datetime.now().strftime('%Y-%m-%d')))
                conn.commit()
                conn.close()
                st.success(f"✅ Customer {name} added successfully!")
                st.balloons()
                st.rerun()
    
    # View customers
    conn = sqlite3.connect('pharma.db')
    customers_df = pd.read_sql_query("SELECT * FROM customers", conn)
    conn.close()
    
    if not customers_df.empty:
        search = st.text_input("🔍 Search customers by name, city, or product", "")
        
        if search:
            customers_df = customers_df[
                customers_df['name'].str.contains(search, case=False) |
                customers_df['city'].str.contains(search, case=False) |
                customers_df['product'].str.contains(search, case=False) |
                customers_df['gst_number'].str.contains(search, case=False)
            ]
        
        st.dataframe(
            customers_df[['name', 'phone', 'city', 'product', 'monthly_req', 
                         'gst_number', 'prescription_required', 'status']],
            use_container_width=True
        )
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Customers", len(customers_df))
        with col2:
            st.metric("Active Customers", len(customers_df[customers_df['status'] == 'Active']))
        with col3:
            st.metric("Cities", customers_df['city'].nunique())
        with col4:
            st.metric("Products", customers_df['product'].nunique())
    else:
        st.info("👋 No customers yet. Add your first customer above!")

# ============= ORDER MANAGEMENT =============
def order_page():
    st.header("📦 Order Management")
    
    conn = sqlite3.connect('pharma.db')
    customers = pd.read_sql_query("SELECT name, gst_number FROM customers", conn)
    conn.close()
    
    with st.expander("➕ Create New Order", expanded=False):
        with st.form("order_form"):
            col1, col2 = st.columns(2)
            with col1:
                if not customers.empty:
                    customer = st.selectbox("Select Customer", customers['name'].tolist())
                    customer_gst = customers[customers['name'] == customer]['gst_number'].values[0] if len(customers) > 0 else ""
                else:
                    st.warning("Add customers first")
                    customer = None
                    customer_gst = ""
                product = st.selectbox("Product", PRODUCTS)
            with col2:
                quantity = st.number_input("Quantity", min_value=1)
                amount = quantity * PRICE_PER_UNIT
                st.write(f"💰 Amount: ₹{amount:,.2f}")
            
            delivery_address = st.text_area("Delivery Address")
            notes = st.text_area("Order Notes (optional)")
            
            submitted = st.form_submit_button("✅ Create Order", use_container_width=True)
            
            if submitted and customer and delivery_address:
                order_id = f"ORD{datetime.now().strftime('%Y%m%d%H%M%S')}"
                conn = sqlite3.connect('pharma.db')
                c = conn.cursor()
                c.execute('''INSERT INTO orders 
                           (order_id, customer_name, product, quantity, amount, 
                            payment_status, order_date, delivery_address, gst_number, notes)
                           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                           (order_id, customer, product, quantity, amount, 'pending',
                            datetime.now().strftime('%Y-%m-%d'), delivery_address, customer_gst, notes))
                conn.commit()
                conn.close()
                st.success(f"✅ Order {order_id} created successfully!")
                st.balloons()
                st.rerun()
    
    conn = sqlite3.connect('pharma.db')
    orders_df = pd.read_sql_query("SELECT * FROM orders ORDER BY order_date DESC", conn)
    conn.close()
    
    if not orders_df.empty:
        status_filter = st.selectbox("Filter by status", ["All", "pending", "paid"])
        if status_filter != "All":
            orders_df = orders_df[orders_df['payment_status'] == status_filter]
        
        for idx, order in orders_df.iterrows():
            with st.container():
                col1, col2, col3, col4, col5 = st.columns([2, 2, 1, 1.5, 2])
                
                with col1:
                    st.markdown(f"**{order['customer_name']}**")
                    st.caption(f"Order: {order['order_id']}")
                
                with col2:
                    st.markdown(f"💊 {order['product']}")
                    st.caption(f"📦 Qty: {order['quantity']}")
                
                with col3:
                    st.markdown(f"💰 ₹{order['amount']:,.0f}")
                
                with col4:
                    if order['payment_status'] == 'paid':
                        st.markdown("✅ **PAID**")
                    else:
                        st.markdown("⏳ **PENDING**")
                        if st.button(f"Mark Paid", key=f"pay_{order['id']}"):
                            conn = sqlite3.connect('pharma.db')
                            c = conn.cursor()
                            c.execute("UPDATE orders SET payment_status='paid' WHERE id=?", (order['id'],))
                            conn.commit()
                            conn.close()
                            st.rerun()
                
                with col5:
                    with st.expander("📋 Details"):
                        st.write(f"**GST:** {order['gst_number']}")
                        st.write(f"**Delivery:** {order['delivery_address']}")
                        st.write(f"**Date:** {order['order_date']}")
                        if order['notes']:
                            st.write(f"**Notes:** {order['notes']}")
                
                st.markdown("---")
        
        total_amount = orders_df['amount'].sum()
        paid_amount = orders_df[orders_df['payment_status'] == 'paid']['amount'].sum()
        pending_amount = orders_df[orders_df['payment_status'] == 'pending']['amount'].sum()
        
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Orders", len(orders_df))
        col2.metric("Total Value", f"₹{total_amount:,.0f}")
        col3.metric("Collected", f"₹{paid_amount:,.0f}", 
                   f"{paid_amount/total_amount*100:.0f}%" if total_amount>0 else "0%")
        col4.metric("Pending", f"₹{pending_amount:,.0f}")
    else:
        st.info("No orders yet")

# ============= REMINDER FUNCTION =============
def send_reminders():
    st.header("📱 Send Reminders")
    
    conn = sqlite3.connect('pharma.db')
    customers_df = pd.read_sql_query("SELECT * FROM customers WHERE status='Active'", conn)
    conn.close()
    
    if customers_df.empty:
        st.info("No active customers to send reminders to")
        return
    
    st.info(f"📊 **{len(customers_df)}** active customers found")
    
    # Option 1: Send to all
    st.subheader("📤 Send to ALL Customers")
    if st.button("📢 Send Reminders to ALL Customers", use_container_width=True):
        conn = sqlite3.connect('pharma.db')
        c = conn.cursor()
        for _, customer in customers_df.iterrows():
            c.execute('''INSERT INTO reminder_log 
                       (reminder_date, customer_name, product, phone, status)
                       VALUES (?, ?, ?, ?, ?)''',
                       (datetime.now().strftime('%Y-%m-%d'), 
                        customer['name'], customer['product'], 
                        customer['phone'], 'sent'))
        conn.commit()
        conn.close()
        
        st.success(f"✅ Reminders sent to {len(customers_df)} customers!")
        st.balloons()
        
        with st.expander("View recipients"):
            for _, customer in customers_df.iterrows():
                st.write(f"  • {customer['name']} - {customer['phone']} - {customer['product']}")
    
    st.markdown("---")
    
    # Option 2: Send by product
    st.subheader("💊 Send by Product")
    products = customers_df['product'].unique()
    
    for product in products:
        product_customers = customers_df[customers_df['product'] == product]
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.write(f"**{product}** - {len(product_customers)} customers")
        
        with col2:
            if st.button(f"Send", key=f"remind_{product}"):
                conn = sqlite3.connect('pharma.db')
                c = conn.cursor()
                for _, customer in product_customers.iterrows():
                    c.execute('''INSERT INTO reminder_log 
                               (reminder_date, customer_name, product, phone, status)
                               VALUES (?, ?, ?, ?, ?)''',
                               (datetime.now().strftime('%Y-%m-%d'), 
                                customer['name'], customer['product'], 
                                customer['phone'], 'sent'))
                conn.commit()
                conn.close()
                st.success(f"✅ Reminders sent to {len(product_customers)} customers taking {product}!")
    
    st.markdown("---")
    
    # View reminder history
    st.subheader("📜 Recent Reminders")
    conn = sqlite3.connect('pharma.db')
    history = pd.read_sql_query("SELECT * FROM reminder_log ORDER BY reminder_date DESC LIMIT 10", conn)
    conn.close()
    
    if not history.empty:
        st.dataframe(history[['reminder_date', 'customer_name', 'product', 'phone']], use_container_width=True)
    else:
        st.info("No reminders sent yet")

# ============= REPORT PAGE =============
def report_page():
    st.header("📊 Business Reports")
    
    st.markdown(f"""
    <div style='background: linear-gradient(135deg, {PRIMARY_COLOR} 0%, {SECONDARY_COLOR} 100%); 
                padding: 20px; border-radius: 15px; color: white; margin-bottom: 20px;'>
        <h2 style='margin:0;'>{COMPANY_NAME}</h2>
        <p style='margin:0;'>{COMPANY_ADDRESS}</p>
        <p style='margin:0;'>📞 {COMPANY_PHONE} | ✉️ {COMPANY_EMAIL}</p>
    </div>
    """, unsafe_allow_html=True)
    
    conn = sqlite3.connect('pharma.db')
    orders_df = pd.read_sql_query("SELECT * FROM orders", conn)
    customers_df = pd.read_sql_query("SELECT * FROM customers", conn)
    reminders_df = pd.read_sql_query("SELECT * FROM reminder_log", conn)
    conn.close()
    
    if not orders_df.empty:
        col1, col2 = st.columns(2)
        with col1:
            start_date = st.date_input("Start Date", datetime.now().replace(day=1))
        with col2:
            end_date = st.date_input("End Date", datetime.now())
        
        orders_df['order_date'] = pd.to_datetime(orders_df['order_date'])
        mask = (orders_df['order_date'] >= pd.Timestamp(start_date)) & (orders_df['order_date'] <= pd.Timestamp(end_date))
        filtered_orders = orders_df.loc[mask]
        
        if not filtered_orders.empty:
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Orders", len(filtered_orders))
            with col2:
                total_revenue = filtered_orders['amount'].sum()
                st.metric("Total Revenue", f"₹{total_revenue:,.0f}")
            with col3:
                paid = filtered_orders[filtered_orders['payment_status'] == 'paid']['amount'].sum()
                st.metric("Collected", f"₹{paid:,.0f}")
            with col4:
                pending = filtered_orders[filtered_orders['payment_status'] == 'pending']['amount'].sum()
                st.metric("Pending", f"₹{pending:,.0f}")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Payment Status")
                payment_data = filtered_orders['payment_status'].value_counts().reset_index()
                payment_data.columns = ['Status', 'Count']
                fig = px.pie(payment_data, values='Count', names='Status',
                            color_discrete_map={'paid': PRIMARY_COLOR, 'pending': '#f59e0b'})
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                st.subheader("Revenue by Product")
                product_data = filtered_orders.groupby('product')['amount'].sum().reset_index()
                fig = px.bar(product_data, x='product', y='amount',
                            color_discrete_sequence=[PRIMARY_COLOR])
                st.plotly_chart(fig, use_container_width=True)
            
            # Download report
            csv = filtered_orders.to_csv(index=False)
            st.download_button(
                label="📥 Download Report",
                data=csv,
                file_name=f"report_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )
        else:
            st.info("No orders in selected date range")
    else:
        st.info("No data to generate reports")

# ============= MAIN APP =============
def main_app():
    with st.sidebar:
        st.markdown(f"""
        <div style='text-align: center; padding: 10px;'>
            <h2 style='color: {PRIMARY_COLOR};'>{COMPANY_NAME}</h2>
            <p style='font-size: 12px;'>{COMPANY_ADDRESS[:30]}...</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown(f"### 👤 {st.session_state.username}")
        st.markdown(f"**Role:** {st.session_state.role}")
        st.markdown("---")
        
        selected = option_menu(
            menu_title=None,
            options=["Dashboard", "Customers", "Orders", "Reminders", "Reports"],
            icons=["house", "people", "cart", "bell", "graph-up"],
            menu_icon="cast",
            default_index=0,
            styles={
                "icon": {"color": PRIMARY_COLOR, "font-size": "20px"},
                "nav-link-selected": {"background-color": PRIMARY_COLOR},
            }
        )
        
        st.markdown("---")
        st.markdown(f"**📞 {COMPANY_PHONE}**")
        st.markdown(f"**✉️ {COMPANY_EMAIL}**")
        
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.logged_in = False
            st.rerun()
    
    if selected == "Dashboard":
        dashboard_page()
    elif selected == "Customers":
        customer_page()
    elif selected == "Orders":
        order_page()
    elif selected == "Reminders":
        send_reminders()
    elif selected == "Reports":
        report_page()

# ============= MAIN =============
def main():
    if not st.session_state.logged_in:
        login_page()
    else:
        main_app()

if __name__ == "__main__":
    main()