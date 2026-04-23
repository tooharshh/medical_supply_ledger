
# --- Imports and app initialization at the top ---
import pandas as pd
from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
import mysql.connector
import bcrypt
from functools import wraps

# --- Database connection helper ---
def get_db_connection():
    return mysql.connector.connect(
        host='localhost',
        user='root',         # <-- CHANGE if needed
        password='1234567890',         # <-- CHANGE if needed
        database='medical_supply_ledger'  # <-- CHANGE to your DB name
    )

app = Flask(__name__)
app.secret_key = 'supersecretkey2026'  # Change this in production

# --- Redirect root to login if not authenticated ---
@app.before_request
def require_login_for_all():
    allowed_routes = ['login', 'static']
    if request.endpoint not in allowed_routes and 'user_id' not in session:
        return redirect(url_for('login'))

from flask import session, redirect, url_for, flash

import bcrypt

# Initialize Flask app before setting secret_key
app = Flask(__name__)
app.secret_key = 'supersecretkey2026'  # Change this in production

# --- Login required decorator ---
from functools import wraps
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'admin':
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# --- Login Route ---
@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute('SELECT * FROM USERS WHERE username = %s', (username,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        if user and bcrypt.checkpw(password.encode('utf-8'), user['password_hash'].encode('utf-8')):
            session['user_id'] = user['user_id']
            session['username'] = user['username']
            session['role'] = user['role']
            return redirect(url_for('view_orders'))
        else:
            error = 'Invalid username or password.'
    return render_template('login.html', error=error)

# --- Logout Route ---
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/')
@login_required
def index():
    """Main dashboard page"""
    return render_template('index.html')

@app.route('/api/overview')
def get_overview():
    """Get database overview statistics"""
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    # Total sales
    cursor.execute("SELECT COUNT(*) as total FROM SALES")
    total_sales = cursor.fetchone()['total']
    # Total customers
    cursor.execute("SELECT COUNT(*) as total FROM CUSTOMER")
    total_customers = cursor.fetchone()['total']
    # Total medicines
    cursor.execute("SELECT COUNT(*) as total FROM MEDICINES")
    total_medicines = cursor.fetchone()['total']
    # Date range
    cursor.execute("SELECT MIN(sale_date) as first_date, MAX(sale_date) as last_date FROM SALES")
    date_range = cursor.fetchone()
    # Total revenue
    cursor.execute("""
        SELECT SUM(sd.quantity * sd.price) as total_revenue
        FROM SALES_DETAILS sd
    """)
    total_revenue = cursor.fetchone()['total_revenue'] or 0
    cursor.close()
    conn.close()
    return jsonify({
        'total_sales': total_sales,
        'total_customers': total_customers,
        'total_medicines': total_medicines,
        'first_date': date_range['first_date'].strftime('%Y-%m-%d') if date_range['first_date'] else None,
        'last_date': date_range['last_date'].strftime('%Y-%m-%d') if date_range['last_date'] else None,
        'total_revenue': float(total_revenue)
    })

@app.route('/history')
@login_required
def history_ledger():
    page = int(request.args.get('page', 1))
    per_page = 50
    max_records = 500
    offset = (page - 1) * per_page
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    # Get total count (up to 500)
    cursor.execute('''
        SELECT COUNT(*) as total FROM (
            SELECT s.sale_id
            FROM SALES s
            JOIN SALES_DETAILS sd ON s.sale_id = sd.sale_id
            JOIN CUSTOMER c ON s.customer_id = c.customer_id
            JOIN MEDICINES m ON sd.medicine_id = m.medicine_id
            ORDER BY s.sale_date DESC
            LIMIT %s
        ) as limited
    ''', (max_records,))
    total_records = cursor.fetchone()['total']
    total_pages = (total_records + per_page - 1) // per_page
    # Fetch paginated sales transactions (up to 500 most recent)
    cursor.execute('''
        SELECT * FROM (
            SELECT 
                s.sale_date AS date,
                'Sale' AS type,
                c.name AS customer,
                m.medicine_name AS medicine,
                sd.quantity,
                sd.price,
                (sd.quantity * sd.price) AS total
            FROM SALES s
            JOIN SALES_DETAILS sd ON s.sale_id = sd.sale_id
            JOIN CUSTOMER c ON s.customer_id = c.customer_id
            JOIN MEDICINES m ON sd.medicine_id = m.medicine_id
            ORDER BY s.sale_date DESC
            LIMIT %s
        ) as limited
        LIMIT %s OFFSET %s
    ''', (max_records, per_page, offset))
    ledger = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('history_ledger.html', ledger=ledger, page=page, total_pages=total_pages)

@app.route('/api/quarterly-sales')
def get_quarterly_sales():
    """Get quarterly sales data"""
    conn = get_db_connection()
    
    query = """
    SELECT 
        CONCAT(YEAR(s.sale_date), '-Q', QUARTER(s.sale_date)) as quarter,
        SUM(sd.quantity * sd.price) as revenue,
        COUNT(DISTINCT s.sale_id) as num_sales
    FROM SALES s
    JOIN SALES_DETAILS sd ON s.sale_id = sd.sale_id
    GROUP BY CONCAT(YEAR(s.sale_date), '-Q', QUARTER(s.sale_date))
    ORDER BY quarter
    """
    
    df = pd.read_sql(query, conn)
    conn.close()
    
    return jsonify({
        'quarters': df['quarter'].tolist(),
        'revenue': df['revenue'].tolist(),
        'num_sales': df['num_sales'].tolist()
    })

@app.route('/api/monthly-sales')
def get_monthly_sales():
    """Get monthly sales data"""
    conn = get_db_connection()
    
    query = """
    SELECT 
        DATE_FORMAT(s.sale_date, '%Y-%m') as month,
        SUM(sd.quantity * sd.price) as revenue,
        COUNT(DISTINCT s.sale_id) as num_sales
    FROM SALES s
    JOIN SALES_DETAILS sd ON s.sale_id = sd.sale_id
    GROUP BY DATE_FORMAT(s.sale_date, '%Y-%m')
    ORDER BY month
    """
    
    df = pd.read_sql(query, conn)
    conn.close()
    
    return jsonify({
        'months': df['month'].tolist(),
        'revenue': df['revenue'].tolist(),
        'num_sales': df['num_sales'].tolist()
    })

@app.route('/api/top-medicines')
def get_top_medicines():
    """Get top selling medicines"""
    limit = request.args.get('limit', 10, type=int)
    conn = get_db_connection()
    
    query = f"""
    SELECT 
        m.medicine_name,
        SUM(sd.quantity) as total_quantity,
        SUM(sd.quantity * sd.price) as total_revenue,
        COUNT(DISTINCT sd.sale_id) as num_transactions
    FROM MEDICINES m
    JOIN SALES_DETAILS sd ON m.medicine_id = sd.medicine_id
    GROUP BY m.medicine_id, m.medicine_name
    ORDER BY total_quantity DESC
    LIMIT {limit}
    """
    
    df = pd.read_sql(query, conn)
    conn.close()
    
    return jsonify({
        'medicines': df['medicine_name'].tolist(),
        'quantities': df['total_quantity'].tolist(),
        'revenues': df['total_revenue'].tolist(),
        'transactions': df['num_transactions'].tolist()
    })

@app.route('/api/stockout-risk')
def get_stockout_risk():
    """Get medicines with stockout risk"""
    conn = get_db_connection()
    
    query = """
    SELECT 
        m.medicine_name,
        m.category,
        COALESCE(SUM(sd.quantity), 0) as total_sold,
        COALESCE((SELECT SUM(quantity) FROM PURCHASE_DETAILS WHERE medicine_id = m.medicine_id), 0) as total_purchased,
        CASE 
            WHEN COALESCE((SELECT SUM(quantity) FROM PURCHASE_DETAILS WHERE medicine_id = m.medicine_id), 0) > 0
            THEN ROUND(COALESCE(SUM(sd.quantity), 0) / (SELECT SUM(quantity) FROM PURCHASE_DETAILS WHERE medicine_id = m.medicine_id) * 100, 1)
            ELSE 0
        END as utilization_pct
    FROM MEDICINES m
    LEFT JOIN SALES_DETAILS sd ON m.medicine_id = sd.medicine_id
    GROUP BY m.medicine_id, m.medicine_name, m.category
    HAVING utilization_pct > 0
    ORDER BY utilization_pct DESC
    LIMIT 20
    """
    
    df = pd.read_sql(query, conn)
    conn.close()
    
    # Classify risk level
    df['risk_level'] = df['utilization_pct'].apply(
        lambda x: 'Critical' if x >= 90 else ('High' if x >= 80 else ('Medium' if x >= 70 else 'Low'))
    )
    
    return jsonify({
        'medicines': df['medicine_name'].tolist(),
        'categories': df['category'].tolist(),
        'total_sold': df['total_sold'].tolist(),
        'total_purchased': df['total_purchased'].tolist(),
        'utilization_pct': df['utilization_pct'].tolist(),
        'risk_levels': df['risk_level'].tolist()
    })

@app.route('/api/category-distribution')
def get_category_distribution():
    """Get sales distribution by category"""
    conn = get_db_connection()
    
    query = """
    SELECT 
        m.category,
        SUM(sd.quantity * sd.price) as revenue,
        SUM(sd.quantity) as quantity
    FROM MEDICINES m
    JOIN SALES_DETAILS sd ON m.medicine_id = sd.medicine_id
    GROUP BY m.category
    ORDER BY revenue DESC
    """
    
    df = pd.read_sql(query, conn)
    conn.close()
    
    return jsonify({
        'categories': df['category'].tolist(),
        'revenues': df['revenue'].tolist(),
        'quantities': df['quantity'].tolist()
    })

@app.route('/api/customer-segments')
def get_customer_segments():
    """Get customer segmentation data"""
    conn = get_db_connection()
    
    query = """
    SELECT 
        c.customer_id,
        c.name,
        COUNT(DISTINCT s.sale_id) as purchase_count,
        SUM(sd.quantity * sd.price) as total_spent,
        MIN(s.sale_date) as first_purchase,
        MAX(s.sale_date) as last_purchase
    FROM CUSTOMER c
    JOIN SALES s ON c.customer_id = s.customer_id
    JOIN SALES_DETAILS sd ON s.sale_id = sd.sale_id
    GROUP BY c.customer_id, c.name
    """
    
    df = pd.read_sql(query, conn)
    conn.close()
    
    # Segment customers
    df['segment'] = df['purchase_count'].apply(
        lambda x: 'VIP' if x >= 300 else ('Regular' if x >= 50 else 'Occasional')
    )
    
    # Get segment summary
    segment_summary = df.groupby('segment').agg({
        'customer_id': 'count',
        'total_spent': 'sum',
        'purchase_count': 'mean'
    }).reset_index()
    
    return jsonify({
        'segments': segment_summary['segment'].tolist(),
        'customer_counts': segment_summary['customer_id'].tolist(),
        'total_revenues': segment_summary['total_spent'].tolist(),
        'avg_purchases': segment_summary['purchase_count'].tolist()
    })

@app.route('/api/seasonal-trends')
def get_seasonal_trends():
    """Get seasonal sales trends"""
    conn = get_db_connection()
    
    query = """
    SELECT 
        MONTH(s.sale_date) as month_num,
        MONTHNAME(s.sale_date) as month_name,
        SUM(sd.quantity * sd.price) as revenue,
        COUNT(DISTINCT s.sale_id) as num_sales
    FROM SALES s
    JOIN SALES_DETAILS sd ON s.sale_id = sd.sale_id
    GROUP BY MONTH(s.sale_date), MONTHNAME(s.sale_date)
    ORDER BY month_num
    """
    
    df = pd.read_sql(query, conn)
    conn.close()
    
    # Average across years
    monthly_avg = df.groupby(['month_num', 'month_name']).agg({
        'revenue': 'mean',
        'num_sales': 'mean'
    }).reset_index().sort_values('month_num')
    
    return jsonify({
        'months': monthly_avg['month_name'].tolist(),
        'average_revenue': monthly_avg['revenue'].tolist(),
        'average_sales': monthly_avg['num_sales'].tolist()
    })

@app.route('/api/top-customers')
def get_top_customers():
    """Get top spending customers"""
    limit = request.args.get('limit', 10, type=int)
    conn = get_db_connection()
    
    query = f"""
    SELECT 
        c.name,
        COUNT(DISTINCT s.sale_id) as purchase_count,
        SUM(sd.quantity * sd.price) as total_spent,
        AVG(sd.quantity * sd.price) as avg_transaction
    FROM CUSTOMER c
    JOIN SALES s ON c.customer_id = s.customer_id
    JOIN SALES_DETAILS sd ON s.sale_id = sd.sale_id
    GROUP BY c.customer_id, c.name
    ORDER BY total_spent DESC
    LIMIT {limit}
    """
    
    df = pd.read_sql(query, conn)
    conn.close()
    
    return jsonify({
        'customers': df['name'].tolist(),
        'purchase_counts': df['purchase_count'].tolist(),
        'total_spent': df['total_spent'].tolist(),
        'avg_transaction': df['avg_transaction'].tolist()
    })

@app.route('/api/medicine-trends')
def get_medicine_trends():
    """Get time-series trends for top medicines"""
    conn = get_db_connection()
    
    # Get top 5 medicines
    top_meds_query = """
    SELECT m.medicine_id, m.medicine_name
    FROM MEDICINES m
    JOIN SALES_DETAILS sd ON m.medicine_id = sd.medicine_id
    GROUP BY m.medicine_id, m.medicine_name
    ORDER BY SUM(sd.quantity) DESC
    LIMIT 5
    """
    
    top_meds = pd.read_sql(top_meds_query, conn)
    
    # Get monthly data for these medicines
    query = f"""
    SELECT 
        m.medicine_name,
        DATE_FORMAT(s.sale_date, '%Y-%m') as month,
        SUM(sd.quantity) as quantity
    FROM SALES_DETAILS sd
    JOIN MEDICINES m ON sd.medicine_id = m.medicine_id
    JOIN SALES s ON sd.sale_id = s.sale_id
    WHERE m.medicine_id IN ({','.join(map(str, top_meds['medicine_id'].tolist()))})
    GROUP BY m.medicine_name, DATE_FORMAT(s.sale_date, '%Y-%m')
    ORDER BY month, m.medicine_name
    """
    
    df = pd.read_sql(query, conn)
    conn.close()
    
    # Pivot data for easier charting
    pivot_df = df.pivot(index='month', columns='medicine_name', values='quantity').fillna(0)
    
    result = {
        'months': pivot_df.index.tolist(),
        'medicines': {}
    }
    
    for med in pivot_df.columns:
        result['medicines'][med] = pivot_df[med].tolist()
    
    return jsonify(result)

@app.route('/api/revenue-forecast')
def get_revenue_forecast():
    """Get historical revenue and simple forecast"""
    conn = get_db_connection()
    
    query = """
    SELECT 
        DATE_FORMAT(s.sale_date, '%Y-%m') as month,
        SUM(sd.quantity * sd.price) as revenue
    FROM SALES s
    JOIN SALES_DETAILS sd ON s.sale_id = sd.sale_id
    GROUP BY DATE_FORMAT(s.sale_date, '%Y-%m')
    ORDER BY month
    """
    
    df = pd.read_sql(query, conn)
    conn.close()
    
    # Simple moving average forecast (3-month)
    df['forecast'] = df['revenue'].rolling(window=3).mean().shift(1)
    
    return jsonify({
        'months': df['month'].tolist(),
        'actual_revenue': df['revenue'].tolist(),
        'forecasted_revenue': df['forecast'].fillna(0).tolist()
    })


from datetime import date

@app.route('/add-medicine', methods=['GET', 'POST'])
@login_required
def add_medicine():
    message = None
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    # Fetch all medicines for the dropdown
    cursor.execute('SELECT medicine_id, medicine_name, category FROM MEDICINES ORDER BY medicine_name')
    medicines = cursor.fetchall()
    cursor.close()
    conn.close()
    if request.method == 'POST':
        name = request.form.get('medicine_name')
        category = request.form.get('category')
        price = request.form.get('price')
        expiry_date = request.form.get('expiry_date')
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO MEDICINES (medicine_name, category, price, expiry_date)
                VALUES (%s, %s, %s, %s)
            ''', (name, category, price, expiry_date if expiry_date else None))
            conn.commit()
            message = 'Medicine added successfully!'
        except Exception as e:
            message = f'Error: {str(e)}'
        finally:
            cursor.close()
            conn.close()
        # Refresh medicines list after adding
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute('SELECT medicine_id, medicine_name, category FROM MEDICINES ORDER BY medicine_name')
        medicines = cursor.fetchall()
        cursor.close()
        conn.close()
    return render_template('add_medicine.html', message=message, medicines=medicines, current_date=date.today().isoformat())

# Add stock route
@app.route('/add-stock', methods=['POST'])
@login_required
def add_stock():
    medicine_id = request.form.get('medicine_id')
    quantity = request.form.get('quantity')
    purchase_date = request.form.get('purchase_date')
    cost_price = request.form.get('cost_price')
    supplier_id = 1  # You can make this dynamic if you want
    message = None
    if not (medicine_id and quantity and purchase_date and cost_price):
        message = 'All fields are required to add stock.'
    else:
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            # 1. Insert into PURCHASE
            cursor.execute('''
                INSERT INTO PURCHASE (supplier_id, purchase_date)
                VALUES (%s, %s)
            ''', (supplier_id, purchase_date))
            purchase_id = cursor.lastrowid

            # 2. Insert into PURCHASE_DETAILS
            cursor.execute('''
                INSERT INTO PURCHASE_DETAILS (purchase_id, medicine_id, quantity, cost_price)
                VALUES (%s, %s, %s, %s)
            ''', (purchase_id, medicine_id, quantity, cost_price))
            conn.commit()
            message = 'Stock added successfully!'
        except Exception as e:
            message = f'Error: {str(e)}'
        finally:
            cursor.close()
            conn.close()
    # After adding stock, redirect back to add-medicine page with message
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT medicine_id, medicine_name, category FROM MEDICINES ORDER BY medicine_name')
    medicines = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('add_medicine.html', message=message, medicines=medicines, current_date=date.today().isoformat())


@app.route('/medicine-stock')
@login_required
def medicine_stock():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    # Calculate stock: total purchased - total sold
    cursor.execute('''
        SELECT m.medicine_name, m.category, m.price, m.expiry_date,
            COALESCE((SELECT SUM(pd.quantity) FROM PURCHASE_DETAILS pd WHERE pd.medicine_id = m.medicine_id), 0)
            - COALESCE((SELECT SUM(sd.quantity) FROM SALES_DETAILS sd WHERE sd.medicine_id = m.medicine_id), 0) AS stock
        FROM MEDICINES m
        ORDER BY m.medicine_name
    ''')
    medicines = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('medicine_stock.html', medicines=medicines)

# --- Order Medicine Route ---
@app.route('/order-medicine', methods=['GET', 'POST'])
@login_required
def order_medicine():
    message = None
    available_medicines = []
    # Fetch medicines with stock > 0
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute('''
            SELECT m.medicine_name, m.category, m.price,
                COALESCE((SELECT SUM(pd.quantity) FROM PURCHASE_DETAILS pd WHERE pd.medicine_id = m.medicine_id), 0)
                - COALESCE((SELECT SUM(sd.quantity) FROM SALES_DETAILS sd WHERE sd.medicine_id = m.medicine_id), 0) AS stock
            FROM MEDICINES m
            ORDER BY m.medicine_name
        ''')
        meds = cursor.fetchall()
        available_medicines = [m for m in meds if m['stock'] and m['stock'] > 0]
        cursor.close()
        conn.close()
    except Exception as e:
        available_medicines = []
    if request.method == 'POST':
        customer_name = request.form.get('customer_name')
        medicine_name = request.form.get('medicine_name')
        quantity = request.form.get('quantity')
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO orders (customer_name, medicine_name, quantity, order_date, order_status)
                VALUES (%s, %s, %s, NOW(), 'Pending')
            ''', (customer_name, medicine_name, quantity))
            conn.commit()
            cursor.close()
            conn.close()
            message = 'Order submitted successfully! Status: Pending.'
        except Exception as e:
            message = f'Error submitting order: {str(e)}'
    return render_template('order_medicine.html', message=message, available_medicines=available_medicines)


# --- View Orders Route ---
@app.route('/view-orders')
@login_required
def view_orders():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT order_id, customer_name, medicine_name, quantity, order_date, order_status FROM ORDERS ORDER BY order_date DESC')
    orders = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('view_orders.html', orders=orders)

# --- Update Order Status Route ---
from flask import redirect, url_for, request as flask_request
@app.route('/update-order-status', methods=['POST'])
@login_required
def update_order_status():
    order_id = flask_request.form.get('order_id')
    new_status = flask_request.form.get('order_status')
    if order_id and new_status in ['Pending', 'Fulfilled', 'Cancelled']:
        try:
            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)
            # Get current status and order details
            cursor.execute('SELECT order_status, medicine_name, quantity FROM ORDERS WHERE order_id = %s', (order_id,))
            order = cursor.fetchone()
            # Only auto-deduct if changing to Fulfilled and was not already Fulfilled
            if order and order['order_status'] != 'Fulfilled' and new_status == 'Fulfilled':
                # Find medicine_id for the medicine_name
                cursor.execute('SELECT medicine_id FROM MEDICINES WHERE medicine_name = %s', (order['medicine_name'],))
                med = cursor.fetchone()
                if med:
                    medicine_id = med['medicine_id']
                    # Insert a negative sale in SALES and SALES_DETAILS to reflect deduction
                    # Create a dummy customer for web orders if needed
                    cursor.execute('SELECT customer_id FROM CUSTOMER WHERE name = %s', ('WebOrder',))
                    cust = cursor.fetchone()
                    if not cust:
                        cursor.execute('INSERT INTO CUSTOMER (name) VALUES (%s)', ('WebOrder',))
                        conn.commit()
                        cursor.execute('SELECT customer_id FROM CUSTOMER WHERE name = %s', ('WebOrder',))
                        cust = cursor.fetchone()
                    customer_id = cust['customer_id']
                    # Insert into SALES
                    cursor.execute('INSERT INTO SALES (customer_id, sale_date) VALUES (%s, NOW())', (customer_id,))
                    sale_id = cursor.lastrowid
                    # Insert into SALES_DETAILS
                    cursor.execute('INSERT INTO SALES_DETAILS (sale_id, medicine_id, quantity, price) VALUES (%s, %s, %s, (SELECT price FROM MEDICINES WHERE medicine_id = %s))',
                                   (sale_id, medicine_id, order['quantity'], medicine_id))
            # Update order status
            cursor.execute('UPDATE ORDERS SET order_status = %s WHERE order_id = %s', (new_status, order_id))
            conn.commit()
            cursor.close()
            conn.close()
        except Exception as e:
            pass  # Optionally, handle/log error
    return redirect(flask_request.referrer or url_for('view_orders'))

if __name__ == "__main__":
    app.run(debug=True)
