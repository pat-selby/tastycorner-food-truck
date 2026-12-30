from flask import Flask, render_template, request, redirect, url_for, session, flash, Response, jsonify
import csv
import os
import json
import sqlite3
import io
import random
import requests
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this-in-production'  # Change this in production!

# Register employee management system
try:
    from employee_routes import register_employee_routes
    register_employee_routes(app)
    print("✓ Employee management system enabled")
except ImportError as e:
    print(f"⚠ Employee system not available: {e}")

# Register Transport System (Shuttle & Ride Share)
try:
    from shuttle_routes import transport_bp
    app.register_blueprint(transport_bp)
    print("✓ Transport system enabled")
except ImportError as e:
    print(f"⚠ Transport system not available: {e}")


# Configuration
DATA_DIR = 'data'
USERS_CSV = os.path.join(DATA_DIR, 'users.csv')
ORDERS_CSV = os.path.join(DATA_DIR, 'orders.csv')
MENU_CSV = os.path.join(DATA_DIR, 'menu.csv')
CATEGORIES_CSV = os.path.join(DATA_DIR, 'categories.csv')
ADMIN_PROFILE_JSON = os.path.join(DATA_DIR, 'admin_profile.json')
EMPLOYEES_DB = os.path.join(DATA_DIR, 'employees.db')
DRIVER_LOCATIONS_JSON = os.path.join(DATA_DIR, 'driver_locations.json')

# Default job categories for employees
JOB_CATEGORIES_DEFAULT = [
    'Server', 'Chef', 'Line Cook', 'Sous Chef', 'Head Chef', 'Prep Cook',
    'Bartender', 'Barista', 'Cashier', 'Host/Hostess', 'Dishwasher',
    'Delivery Driver', 'Manager', 'Assistant Manager', 'Shift Lead',
    'HR', 'Admin', 'Cleaner'
]

# Upload configuration
app.config['UPLOAD_FOLDER'] = os.path.join('static', 'images')
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_uploaded_image(file_storage):
    if not file_storage or file_storage.filename == '' or not allowed_file(file_storage.filename):
        return None
    filename = secure_filename(file_storage.filename)
    name, ext = os.path.splitext(filename)
    counter = 1
    save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    while os.path.exists(save_path):
        filename = f"{name}_{counter}{ext}"
        save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        counter += 1
    file_storage.save(save_path)
    return filename

def get_categories():
    categories = []
    if os.path.exists(CATEGORIES_CSV):
        with open(CATEGORIES_CSV, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            next(reader, None)  # skip header
            for row in reader:
                if row:
                    categories.append(row[0])
    return categories

def save_categories(categories):
    unique_sorted = sorted(set([c.strip() for c in categories if c.strip()]))
    with open(CATEGORIES_CSV, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['category'])
        for category in unique_sorted:
            writer.writerow([category])
    return unique_sorted

def get_user_map():
    users = {}
    if os.path.exists(USERS_CSV):
        with open(USERS_CSV, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                users[row['user_id']] = row['name']
    return users

def get_employee_connection():
    conn = sqlite3.connect(EMPLOYEES_DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_employee_db():
    os.makedirs(DATA_DIR, exist_ok=True)
    with get_employee_connection() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS employees (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_id TEXT UNIQUE NOT NULL,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                gender TEXT,
                dob TEXT,
                mobile TEXT,
                address TEXT,
                job_title TEXT,
                notes TEXT,
                status TEXT DEFAULT 'active',
                created_at TEXT NOT NULL
            )
        ''')
        existing_columns = {row['name'] for row in conn.execute("PRAGMA table_info(employees)")}
        if 'status' not in existing_columns:
            conn.execute("ALTER TABLE employees ADD COLUMN status TEXT DEFAULT 'active'")
        conn.commit()

def employee_id_exists(candidate):
    with get_employee_connection() as conn:
        row = conn.execute(
            "SELECT 1 FROM employees WHERE employee_id = ? LIMIT 1",
            (candidate,)
        ).fetchone()
    return row is not None

def generate_employee_id():
    attempts = 0
    while attempts < 1000:
        candidate = f"{random.randint(0, 999_999):06d}"
        if not employee_id_exists(candidate):
            return candidate
        attempts += 1
    raise ValueError("Unable to generate unique employee ID")

def get_employees(search_query=None, limit=None, status_filter=None):
    query = "SELECT employee_id, first_name, last_name, email, gender, dob, mobile, address, job_title, notes, status, created_at FROM employees"
    params = []
    if search_query:
        query += " WHERE (employee_id LIKE ? OR first_name LIKE ? OR last_name LIKE ? OR email LIKE ? OR mobile LIKE ?)"
        search_term = f"%{search_query}%"
        params.extend([search_term] * 5)
    if status_filter:
        clause = "status = ?"
        if "WHERE" in query:
            query += f" AND {clause}"
        else:
            query += f" WHERE {clause}"
        params.append(status_filter)
    query += " ORDER BY datetime(created_at) DESC"
    if limit:
        query += " LIMIT ?"
        params.append(limit)

    with get_employee_connection() as conn:
        rows = conn.execute(query, params).fetchall()
        return [dict(row) for row in rows]

def create_employee_record(first_name, last_name, email, gender='', dob='', mobile='', address='', job_title='', notes='', status='active'):
    created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    employee_id = generate_employee_id()
    with get_employee_connection() as conn:
        conn.execute('''
            INSERT INTO employees (employee_id, first_name, last_name, email, gender, dob, mobile, address, job_title, notes, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (employee_id, first_name, last_name, email, gender, dob, mobile, address, job_title, notes, status, created_at))
        conn.commit()
    return employee_id

def update_employee_record(employee_id, **fields):
    allowed_fields = {'first_name', 'last_name', 'email', 'gender', 'dob', 'mobile', 'address', 'job_title', 'notes'}
    updates = []
    params = []
    for key, value in fields.items():
        if key in allowed_fields and value is not None:
            updates.append(f"{key} = ?")
            params.append(value)
    if not updates:
        return False
    params.append(employee_id)
    with get_employee_connection() as conn:
        conn.execute(f"UPDATE employees SET {', '.join(updates)} WHERE employee_id = ?", params)
        conn.commit()
    return True

def update_employee_status(employee_id, status):
    if status not in {'active', 'suspended'}:
        return False
    with get_employee_connection() as conn:
        conn.execute("UPDATE employees SET status = ? WHERE employee_id = ?", (status, employee_id))
        conn.commit()
    return True

def delete_employee_record(employee_id):
    with get_employee_connection() as conn:
        conn.execute("DELETE FROM employees WHERE employee_id = ?", (employee_id,))
        conn.commit()

# Louisiana tax rate (state + local average ~9.45%)
TAX_RATE = 0.0945
DELIVERY_FEE = 5.99

# Admin configuration (use environment variables in production)
ADMIN_EMAIL = os.environ.get('ADMIN_EMAIL', 'admin@tastycorner.com')
ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'admin123')

# Create data directory if it doesn't exist
os.makedirs(DATA_DIR, exist_ok=True)

# Initialize CSV files with headers if they don't exist
def init_csv_files():
    # Users CSV
    if not os.path.exists(USERS_CSV):
        with open(USERS_CSV, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['user_id', 'email', 'password_hash', 'name', 'phone', 'address', 'created_at'])
    
    # Orders CSV
    if not os.path.exists(ORDERS_CSV):
        with open(ORDERS_CSV, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['order_id', 'user_id', 'items', 'allergies', 'subtotal', 'tax', 'delivery_fee', 'tip', 'total', 'status', 'delivery_address', 'created_at'])
    
    # Menu CSV
    if not os.path.exists(MENU_CSV):
        with open(MENU_CSV, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['item_id', 'name', 'description', 'price', 'category', 'image'])
        # Add sample menu items
        sample_items = [
            # Appetizers
            ['1', 'Chicken Wings', 'Crispy chicken wings with your choice of sauce', '11.99', 'Appetizers', 'wings.jpg'],
            ['2', 'Mozzarella Sticks', 'Golden fried mozzarella with marinara sauce', '8.99', 'Appetizers', 'mozzarella.jpg'],
            ['3', 'Buffalo Cauliflower', 'Crispy cauliflower tossed in buffalo sauce with blue cheese dip', '9.99', 'Appetizers', 'cauliflower.jpg'],
            ['4', 'Loaded Nachos', 'Tortilla chips topped with cheese, jalapeños, sour cream, and guacamole', '10.99', 'Appetizers', 'nachos.jpg'],
            ['5', 'Shrimp Cocktail', 'Fresh jumbo shrimp with cocktail sauce', '12.99', 'Appetizers', 'shrimp.jpg'],
            ['6', 'Onion Rings', 'Beer-battered onion rings with chipotle aioli', '7.99', 'Appetizers', 'onion-rings.jpg'],
            
            # Salads
            ['7', 'Caesar Salad', 'Fresh romaine lettuce with parmesan, croutons, and Caesar dressing', '10.99', 'Salads', 'caesar.jpg'],
            ['8', 'Garden Salad', 'Mixed greens with tomatoes, cucumbers, carrots, and house vinaigrette', '9.99', 'Salads', 'garden.jpg'],
            ['9', 'Cobb Salad', 'Romaine, grilled chicken, bacon, eggs, avocado, and blue cheese', '13.99', 'Salads', 'cobb.jpg'],
            ['10', 'Greek Salad', 'Fresh vegetables, feta cheese, olives, and Greek dressing', '11.99', 'Salads', 'greek.jpg'],
            
            # Main Course
            ['11', 'Classic Burger', 'Juicy beef patty with lettuce, tomato, onion, and special sauce', '12.99', 'Main Course', 'burger.jpg'],
            ['12', 'BBQ Bacon Burger', 'Beef patty with crispy bacon, cheddar, BBQ sauce, and onion rings', '14.99', 'Main Course', 'bbq-burger.jpg'],
            ['13', 'Margherita Pizza', 'Classic pizza with tomato sauce, mozzarella, and basil', '14.99', 'Main Course', 'pizza.jpg'],
            ['14', 'Pepperoni Pizza', 'Classic pepperoni pizza with mozzarella cheese', '15.99', 'Main Course', 'pepperoni.jpg'],
            ['15', 'Grilled Chicken', 'Tender grilled chicken breast with vegetables and mashed potatoes', '16.99', 'Main Course', 'chicken.jpg'],
            ['16', 'Fish & Chips', 'Beer-battered fish with crispy fries', '13.99', 'Main Course', 'fish.jpg'],
            ['17', 'Ribeye Steak', '12oz ribeye steak cooked to perfection with sides', '24.99', 'Main Course', 'steak.jpg'],
            ['18', 'Pasta Carbonara', 'Creamy pasta with bacon, parmesan, and black pepper', '15.99', 'Main Course', 'carbonara.jpg'],
            ['19', 'Shrimp Scampi', 'Garlic butter shrimp over linguine pasta', '17.99', 'Main Course', 'scampi.jpg'],
            ['20', 'BBQ Ribs', 'Fall-off-the-bone ribs with BBQ sauce and coleslaw', '18.99', 'Main Course', 'ribs.jpg'],
            ['21', 'Chicken Parmesan', 'Breaded chicken with marinara and mozzarella over pasta', '16.99', 'Main Course', 'chicken-parm.jpg'],
            ['22', 'Seafood Platter', 'Grilled fish, shrimp, and scallops with vegetables', '22.99', 'Main Course', 'seafood.jpg'],
            
            # Desserts
            ['23', 'Chocolate Cake', 'Rich chocolate cake with vanilla ice cream', '7.99', 'Desserts', 'cake.jpg'],
            ['24', 'Cheesecake', 'New York style cheesecake with berry compote', '8.99', 'Desserts', 'cheesecake.jpg'],
            ['25', 'Apple Pie', 'Warm apple pie with vanilla ice cream', '7.99', 'Desserts', 'apple-pie.jpg'],
            ['26', 'Ice Cream Sundae', 'Vanilla ice cream with hot fudge, nuts, and whipped cream', '6.99', 'Desserts', 'sundae.jpg'],
            ['27', 'Tiramisu', 'Classic Italian dessert with coffee and mascarpone', '8.99', 'Desserts', 'tiramisu.jpg'],
            ['28', 'Brownie Delight', 'Warm brownie with ice cream and chocolate sauce', '7.99', 'Desserts', 'brownie.jpg'],
            
            # Beverages
            ['29', 'Fresh Lemonade', 'House-made lemonade, sweet and refreshing', '3.99', 'Beverages', 'lemonade.jpg'],
            ['30', 'Iced Tea', 'Freshly brewed iced tea, sweet or unsweetened', '2.99', 'Beverages', 'iced-tea.jpg'],
            ['31', 'Soft Drinks', 'Coca-Cola, Pepsi, Sprite, or Dr. Pepper', '2.49', 'Beverages', 'soda.jpg'],
            ['32', 'Fresh Orange Juice', 'Freshly squeezed orange juice', '4.99', 'Beverages', 'orange-juice.jpg'],
        ]
        with open(MENU_CSV, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerows(sample_items)
    
    if not os.path.exists(CATEGORIES_CSV):
        default_categories = ['Appetizers', 'Salads', 'Main Course', 'Desserts', 'Beverages']
        with open(CATEGORIES_CSV, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['category'])
            for category in default_categories:
                writer.writerow([category])
    
init_csv_files()
init_employee_db()

# Initialize driver locations file
def init_driver_locations():
    if not os.path.exists(DRIVER_LOCATIONS_JSON):
        with open(DRIVER_LOCATIONS_JSON, 'w', encoding='utf-8') as f:
            json.dump({}, f)

def get_driver_location(order_id):
    """Get driver location for an order"""
    if not os.path.exists(DRIVER_LOCATIONS_JSON):
        return None
    try:
        with open(DRIVER_LOCATIONS_JSON, 'r', encoding='utf-8') as f:
            locations = json.load(f)
            return locations.get(str(order_id))
    except:
        return None

def save_driver_location(order_id, lat, lng, driver_name=None):
    """Save driver location for an order"""
    init_driver_locations()
    try:
        with open(DRIVER_LOCATIONS_JSON, 'r', encoding='utf-8') as f:
            locations = json.load(f)
    except:
        locations = {}
    
    locations[str(order_id)] = {
        'lat': lat,
        'lng': lng,
        'driver_name': driver_name,
        'timestamp': datetime.now().isoformat()
    }
    
    with open(DRIVER_LOCATIONS_JSON, 'w', encoding='utf-8') as f:
        json.dump(locations, f, indent=2)

init_driver_locations()

def get_user_by_email(email):
    """Get user by email from CSV"""
    if not os.path.exists(USERS_CSV):
        return None
    with open(USERS_CSV, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row['email'] == email:
                return row
    return None

def create_user(email, password, name, phone, address):
    """Create a new user in CSV"""
    # Get next user_id
    user_id = 1
    if os.path.exists(USERS_CSV):
        with open(USERS_CSV, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            if rows:
                user_id = int(rows[-1]['user_id']) + 1
    
    password_hash = generate_password_hash(password)
    created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    with open(USERS_CSV, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([user_id, email, password_hash, name, phone, address, created_at])
    
    return user_id

def get_menu_items():
    """Get all menu items from CSV"""
    if not os.path.exists(MENU_CSV):
        return []
    items = []
    with open(MENU_CSV, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            row['price'] = float(row['price'])
            items.append(row)
    return items

def save_menu_items(items):
    """Persist menu items to CSV"""
    with open(MENU_CSV, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['item_id', 'name', 'description', 'price', 'category', 'image'])
        for item in items:
            writer.writerow([
                item['item_id'],
                item['name'],
                item['description'],
                f"{float(item['price']):.2f}",
                item['category'],
                item.get('image', '')
            ])

def get_all_orders():
    """Return all orders (admin view)"""
    orders = []
    if os.path.exists(ORDERS_CSV):
        with open(ORDERS_CSV, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                row['items'] = json.loads(row['items'])
                row['allergies'] = json.loads(row['allergies'])
                # Handle missing delivery_address for old orders
                if 'delivery_address' not in row:
                    row['delivery_address'] = ''
                orders.append(row)
    orders.sort(key=lambda x: x['created_at'], reverse=True)
    return orders

def save_orders(orders):
    """Persist orders to CSV"""
    with open(ORDERS_CSV, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['order_id', 'user_id', 'items', 'allergies', 'subtotal', 'tax', 'delivery_fee', 'tip', 'total', 'status', 'delivery_address', 'created_at'])
        for order in orders:
            writer.writerow([
                order['order_id'],
                order['user_id'],
                json.dumps(order['items']),
                json.dumps(order.get('allergies', [])),
                order['subtotal'],
                order['tax'],
                order['delivery_fee'],
                order['tip'],
                order['total'],
                order['status'],
                order.get('delivery_address', ''),
                order['created_at']
            ])

def save_order(user_id, items, allergies, subtotal, tax, delivery_fee, tip, total):
    """Save order to CSV (legacy - use save_order_with_address)"""
    return save_order_with_address(user_id, items, allergies, subtotal, tax, delivery_fee, tip, total, '')

def save_order_with_address(user_id, items, allergies, subtotal, tax, delivery_fee, tip, total, delivery_address):
    """Save order to CSV with delivery address"""
    order_id = 1
    if os.path.exists(ORDERS_CSV):
        with open(ORDERS_CSV, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            if rows:
                order_id = int(rows[-1]['order_id']) + 1
    
    items_json = json.dumps(items)
    allergies_json = json.dumps(allergies) if allergies else '[]'
    created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    # Check if CSV has delivery_address column
    has_delivery_address = False
    if os.path.exists(ORDERS_CSV):
        with open(ORDERS_CSV, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            has_delivery_address = 'delivery_address' in reader.fieldnames
    
    with open(ORDERS_CSV, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        if has_delivery_address:
            writer.writerow([
                order_id,
                user_id,
                items_json,
                allergies_json,
                f"{float(subtotal):.2f}",
                f"{float(tax):.2f}",
                f"{float(delivery_fee):.2f}",
                f"{float(tip):.2f}",
                f"{float(total):.2f}",
                'pending',
                delivery_address,
                created_at
            ])
        else:
            # Legacy format without delivery_address
            writer.writerow([
                order_id,
                user_id,
                items_json,
                allergies_json,
                f"{float(subtotal):.2f}",
                f"{float(tax):.2f}",
                f"{float(delivery_fee):.2f}",
                f"{float(tip):.2f}",
                f"{float(total):.2f}",
                'pending',
                created_at
            ])
    
    return order_id

def is_admin():
    return session.get('is_admin') is True

def render_admin_dashboard():
    menu_items = get_menu_items()
    categories = get_categories()
    profile = load_admin_profile()

    menu_category_set = set(item['category'] for item in menu_items)
    combined_categories = sorted(menu_category_set.union(categories))
    if combined_categories != categories:
        categories = save_categories(combined_categories)

    menu_search = request.args.get('menu_search', '').strip().lower()
    menu_category = request.args.get('menu_category', '').strip()

    filtered_items = menu_items
    if menu_search:
        filtered_items = [item for item in filtered_items if menu_search in item['name'].lower() or menu_search in item['description'].lower()]
    if menu_category:
        filtered_items = [item for item in filtered_items if item['category'] == menu_category]

    orders = get_all_orders()
    user_map = get_user_map()
    for order in orders:
        order['customer_name'] = user_map.get(order['user_id'], 'Guest Customer')

    order_search = request.args.get('order_search', '').strip().lower()
    order_status = request.args.get('order_status', '').strip()

    filtered_orders = orders
    if order_search:
        def matches(order):
            return (order_search in str(order['order_id']).lower() or
                    order_search in order['customer_name'].lower() or
                    order_search in order['created_at'].lower())
        filtered_orders = [order for order in filtered_orders if matches(order)]
    if order_status:
        filtered_orders = [order for order in filtered_orders if order['status'] == order_status]

    total_orders = len(orders)
    total_revenue = sum(float(order['total']) for order in orders) if orders else 0
    pending_orders = sum(1 for order in orders if order['status'] == 'pending')
    completed_orders = sum(1 for order in orders if order['status'] == 'completed')
    average_order_value = total_revenue / total_orders if total_orders else 0
    average_tip = sum(float(order['tip']) for order in orders) / total_orders if total_orders else 0

    new_order_alert = session.pop('has_new_order', False)

    initial_section = request.args.get('section')
    if not initial_section:
        if order_search or order_status or new_order_alert:
            initial_section = 'orders'
        else:
            initial_section = 'overview'

    sales_per_day = {}
    sales_by_week = {}
    sales_by_month = {}
    most_ordered = {}
    orders_by_status = {}
    category_sales = {}
    hour_count = {}
    item_category_map = {item['item_id']: item['category'] for item in menu_items}

    orders_sorted = sorted(orders, key=lambda x: x['created_at'])
    seen_users = set()
    new_customers = 0
    returning_customers = 0

    for order in orders_sorted:
        date_string = order['created_at']
        try:
            dt = datetime.strptime(date_string, '%Y-%m-%d %H:%M:%S')
        except ValueError:
            dt = datetime.strptime(date_string.split('.')[0], '%Y-%m-%d %H:%M:%S')
        date_key = dt.date().isoformat()
        week_key = f"{dt.isocalendar().year}-W{dt.isocalendar().week:02d}"
        month_key = dt.strftime('%Y-%m')

        sales_per_day[date_key] = sales_per_day.get(date_key, 0) + float(order['total'])
        sales_by_week[week_key] = sales_by_week.get(week_key, 0) + float(order['total'])
        sales_by_month[month_key] = sales_by_month.get(month_key, 0) + float(order['total'])
        hour = dt.hour
        hour_count[hour] = hour_count.get(hour, 0) + 1

        status = order['status']
        orders_by_status[status] = orders_by_status.get(status, 0) + 1

        user_id = order['user_id']
        if user_id not in seen_users:
            new_customers += 1
            seen_users.add(user_id)
        else:
            returning_customers += 1

        for item in order['items']:
            most_ordered[item['name']] = most_ordered.get(item['name'], 0) + item['quantity']
            category = item_category_map.get(str(item.get('item_id', '')), item.get('category', 'Other'))
            category_sales[category] = category_sales.get(category, 0) + float(item['price']) * item['quantity']

    busiest_hour = max(hour_count, key=lambda h: hour_count[h]) if hour_count else None

    sales_labels = sorted(sales_per_day.keys())
    sales_values = [round(sales_per_day[label], 2) for label in sales_labels]

    weekly_labels = sorted(sales_by_week.keys())[-8:]
    weekly_values = [round(sales_by_week[label], 2) for label in weekly_labels]

    monthly_labels = sorted(sales_by_month.keys())[-12:]
    monthly_values = [round(sales_by_month[label], 2) for label in monthly_labels]

    most_ordered_sorted = sorted(most_ordered.items(), key=lambda x: x[1], reverse=True)[:7]
    most_labels = [item[0] for item in most_ordered_sorted]
    most_values = [item[1] for item in most_ordered_sorted]

    status_labels = list(orders_by_status.keys())
    status_values = [orders_by_status[label] for label in status_labels]

    category_sorted = sorted(category_sales.items(), key=lambda x: x[1], reverse=True)
    category_labels = [item[0] for item in category_sorted]
    category_values = [round(item[1], 2) for item in category_sorted]
    top_category = category_sorted[0][0] if category_sorted else 'N/A'

    customer_chart = {
        'labels': ['New Customers', 'Returning Customers'],
        'values': [new_customers, returning_customers]
    }

    sales_chart = {
        'labels': sales_labels,
        'values': sales_values
    }

    weekly_chart = {
        'labels': weekly_labels,
        'values': weekly_values
    }

    monthly_chart = {
        'labels': monthly_labels,
        'values': monthly_values
    }

    top_items_chart = {
        'labels': most_labels,
        'values': most_values
    }

    status_chart = {
        'labels': status_labels,
        'values': status_values
    }

    category_chart = {
        'labels': category_labels,
        'values': category_values
    }

    employee_search = request.args.get('employee_search', '').strip()
    employee_status_filter = request.args.get('employee_status', '').strip()
    all_employees = get_employees()
    employee_count = len(all_employees)
    employees_display = get_employees(
        search_query=employee_search or None,
        status_filter=employee_status_filter or None
    ) if (employee_search or employee_status_filter) else all_employees
    recent_employees = all_employees[:5]
    gender_counts = {}
    role_counts = {}
    complete_profiles = 0
    status_counts = {}
    for employee in all_employees:
        gender_label = employee.get('gender') or 'Not set'
        gender_counts[gender_label] = gender_counts.get(gender_label, 0) + 1

        job_title = employee.get('job_title') or 'Unassigned'
        role_counts[job_title] = role_counts.get(job_title, 0) + 1

        if employee.get('email') and employee.get('mobile') and employee.get('address'):
            complete_profiles += 1
        
        status_label = employee.get('status') or 'active'
        status_counts[status_label] = status_counts.get(status_label, 0) + 1

    latest_employee = all_employees[0] if all_employees else None
    top_roles = sorted(role_counts.items(), key=lambda x: x[1], reverse=True)[:4]
    completion_rate = round((complete_profiles / employee_count) * 100, 1) if employee_count else 0
    active_count = status_counts.get('active', 0)
    suspended_count = status_counts.get('suspended', 0)

    recent_activity = []
    for order in sorted(orders, key=lambda x: x['created_at'], reverse=True)[:12]:
        recent_activity.append({
            'order_id': order['order_id'],
            'created_at': order['created_at'],
            'customer': order['customer_name'],
            'total': f"${float(order['total']):.2f}",
            'status': order['status']
        })

    busiest_hour_label = f"{busiest_hour:02d}:00" if busiest_hour is not None else 'N/A'

    # Build job categories for dropdown: defaults + existing job titles (excluding placeholders)
    existing_titles = sorted(t for t in role_counts.keys() if t and t.lower() not in {'unassigned', 'none', 'n/a'})
    job_categories = sorted(set(JOB_CATEGORIES_DEFAULT).union(existing_titles))

    return render_template(
        'admin/dashboard.html',
        menu_items=filtered_items,
        all_categories=categories,
        menu_search=request.args.get('menu_search', ''),
        menu_category=menu_category,
        admin_email=session.get('admin_email', ADMIN_EMAIL),
        profile=profile,
        orders=orders,
        orders_display=filtered_orders,
        order_search=order_search,
        order_status=order_status,
        status_options=['pending', 'preparing', 'out_for_delivery', 'completed', 'cancelled'],
        total_orders=total_orders,
        pending_orders=pending_orders,
        completed_orders=completed_orders,
        total_revenue=total_revenue,
        average_order_value=average_order_value,
        average_tip=average_tip,
        top_category=top_category,
        busiest_hour=busiest_hour_label,
        new_order_alert=new_order_alert,
        initial_section=initial_section,
        sales_chart=json.dumps(sales_chart),
        weekly_chart=json.dumps(weekly_chart),
        monthly_chart=json.dumps(monthly_chart),
        top_items_chart=json.dumps(top_items_chart),
        customer_chart=json.dumps(customer_chart),
        status_chart=json.dumps(status_chart),
        category_chart=json.dumps(category_chart),
        recent_activity=recent_activity,
        employees=employees_display,
        employee_search=employee_search,
        employee_count=employee_count,
        recent_employees=recent_employees,
        latest_employee=latest_employee,
        gender_counts=gender_counts,
        top_roles=top_roles,
        completion_rate=completion_rate,
        status_counts=status_counts,
        active_count=active_count,
        suspended_count=suspended_count,
        employee_status_filter=employee_status_filter,
        job_categories=job_categories
    )

def load_admin_profile():
    if os.path.exists(ADMIN_PROFILE_JSON):
        with open(ADMIN_PROFILE_JSON, 'r', encoding='utf-8') as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                pass
    return {
        'name': 'Administrator',
        'title': 'Site Manager',
        'bio': 'Managing the TastyCorner experience—where every bite tells a story!',
        'avatar': 'admin-avatar.png'
    }

def save_admin_profile(profile):
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(ADMIN_PROFILE_JSON, 'w', encoding='utf-8') as f:
        json.dump(profile, f, indent=2)
    return profile

@app.route('/')
def index():
    """Home page"""
    return render_template('index.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    """User signup"""
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        name = request.form.get('name')
        phone = request.form.get('phone')
        address = request.form.get('address')
        
        if not all([email, password, name, phone, address]):
            flash('Please fill in all fields', 'error')
            return render_template('signup.html')
        
        # Check if user already exists
        if get_user_by_email(email):
            flash('Email already registered. Please sign in.', 'error')
            return render_template('signup.html')
        
        # Create user
        user_id = create_user(email, password, name, phone, address)
        flash('Account created successfully! Please sign in.', 'success')
        return redirect(url_for('signin'))
    
    return render_template('signup.html')

@app.route('/signin', methods=['GET', 'POST'])
def signin():
    """User signin"""
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        if not email or not password:
            flash('Please enter email and password', 'error')
            return render_template('signin.html')
        
        user = get_user_by_email(email)
        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['user_id']
            session['user_name'] = user['name']
            session['user_email'] = user['email']
            flash(f'Welcome back, {user["name"]}!', 'success')
            return redirect(url_for('menu'))
        else:
            flash('Invalid email or password', 'error')
            return render_template('signin.html')
    
    return render_template('signin.html')

@app.route('/signout')
def signout():
    """User signout"""
    session.clear()
    flash('You have been signed out', 'info')
    return redirect(url_for('index'))

@app.route('/menu')
def menu():
    """Menu page"""
    items = get_menu_items()
    
    # Get search query
    search_query = request.args.get('search', '').lower()
    category_filter = request.args.get('category', '')
    
    # Filter items by search query
    if search_query:
        items = [item for item in items if search_query in item['name'].lower() or search_query in item['description'].lower()]
    
    # Filter by category
    if category_filter:
        items = [item for item in items if item['category'] == category_filter]
    
    # Group items by category
    categories = {}
    all_categories = set()
    for item in items:
        category = item['category']
        all_categories.add(category)
        if category not in categories:
            categories[category] = []
        categories[category].append(item)
    
    # Get all unique categories for filter buttons
    all_items = get_menu_items()
    all_categories_list = sorted(set(item['category'] for item in all_items))
    
    # Get wishlist item IDs for easy checking in template
    wishlist_ids = []
    if 'wishlist' in session:
        wishlist_ids = [w['item_id'] for w in session['wishlist']]
    
    return render_template('menu.html', 
                         categories=categories, 
                         all_categories=all_categories_list,
                         search_query=request.args.get('search', ''),
                         category_filter=category_filter,
                         wishlist_ids=wishlist_ids, 
                         user_name=session.get('user_name'))

@app.route('/cart', methods=['GET', 'POST'])
def cart():
    """Shopping cart"""
    if 'user_id' not in session:
        flash('Please sign in to view your cart', 'error')
        return redirect(url_for('signin'))
    
    if request.method == 'POST':
        # Add item to cart
        item_id = request.form.get('item_id')
        quantity = int(request.form.get('quantity', 1))
        allergies = request.form.get('allergies', '')
        
        if 'cart' not in session:
            session['cart'] = []
        
        items = get_menu_items()
        item = next((i for i in items if i['item_id'] == item_id), None)
        
        if item:
            cart_item = {
                'item_id': item_id,
                'name': item['name'],
                'price': float(item['price']),
                'quantity': quantity,
                'allergies': allergies
            }
            session['cart'].append(cart_item)
            session.modified = True
            flash(f'{item["name"]} added to cart!', 'success')
        
        return redirect(url_for('menu'))
    
    cart = session.get('cart', [])
    subtotal = sum(item['price'] * item['quantity'] for item in cart)
    
    return render_template('cart.html', cart=cart, subtotal=subtotal, user_name=session.get('user_name'))

@app.route('/remove_from_cart/<int:index>')
def remove_from_cart(index):
    """Remove item from cart"""
    if 'cart' in session and 0 <= index < len(session['cart']):
        item_name = session['cart'][index]['name']
        session['cart'].pop(index)
        session.modified = True
        flash(f'{item_name} removed from cart', 'info')
    return redirect(url_for('cart'))

@app.route('/wishlist', methods=['GET', 'POST'])
def wishlist():
    """Wishlist page"""
    if 'user_id' not in session:
        flash('Please sign in to view your wishlist', 'error')
        return redirect(url_for('signin'))
    
    if request.method == 'POST':
        # Add item to wishlist
        item_id = request.form.get('item_id')
        
        if 'wishlist' not in session:
            session['wishlist'] = []
        
        items = get_menu_items()
        item = next((i for i in items if i['item_id'] == item_id), None)
        
        if item:
            # Check if item already in wishlist
            wishlist_item_ids = [w['item_id'] for w in session['wishlist']]
            if item_id not in wishlist_item_ids:
                wishlist_item = {
                    'item_id': item_id,
                    'name': item['name'],
                    'price': float(item['price']),
                    'description': item['description'],
                    'image': item['image']
                }
                session['wishlist'].append(wishlist_item)
                session.modified = True
                flash(f'{item["name"]} added to wishlist!', 'success')
            else:
                flash(f'{item["name"]} is already in your wishlist', 'info')
        
        return redirect(url_for('menu'))
    
    wishlist = session.get('wishlist', [])
    return render_template('wishlist.html', wishlist=wishlist, user_name=session.get('user_name'))

@app.route('/remove_from_wishlist/<int:index>')
def remove_from_wishlist(index):
    """Remove item from wishlist"""
    if 'wishlist' in session and 0 <= index < len(session['wishlist']):
        item_name = session['wishlist'][index]['name']
        session['wishlist'].pop(index)
        session.modified = True
        flash(f'{item_name} removed from wishlist', 'info')
    return redirect(url_for('wishlist'))

@app.route('/add_wishlist_to_cart/<int:index>')
def add_wishlist_to_cart(index):
    """Add wishlist item to cart"""
    if 'wishlist' in session and 0 <= index < len(session['wishlist']):
        wishlist_item = session['wishlist'][index]
        
        if 'cart' not in session:
            session['cart'] = []
        
        cart_item = {
            'item_id': wishlist_item['item_id'],
            'name': wishlist_item['name'],
            'price': wishlist_item['price'],
            'quantity': 1,
            'allergies': ''
        }
        session['cart'].append(cart_item)
        session.modified = True
        flash(f'{wishlist_item["name"]} added to cart!', 'success')
    
    return redirect(url_for('wishlist'))

@app.route('/checkout', methods=['GET', 'POST'])
def checkout():
    """Checkout page"""
    if 'user_id' not in session:
        flash('Please sign in to checkout', 'error')
        return redirect(url_for('signin'))
    
    cart = session.get('cart', [])
    if not cart:
        flash('Your cart is empty', 'error')
        return redirect(url_for('menu'))
    
    if request.method == 'POST':
        # Process order
        tip_percentage = request.form.get('tip_percentage')
        custom_tip = request.form.get('custom_tip')
        
        # Get delivery address
        delivery_address_type = request.form.get('delivery_address_type', 'default')
        if delivery_address_type == 'new':
            delivery_address = request.form.get('new_delivery_address', '').strip()
        else:
            # Get default address from user profile
            if os.path.exists(USERS_CSV):
                with open(USERS_CSV, 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        if row['user_id'] == session['user_id']:
                            delivery_address = row.get('address', '')
                            break
                    else:
                        delivery_address = ''
            else:
                delivery_address = ''
        
        if not delivery_address:
            flash('Please provide a delivery address', 'error')
            return redirect(url_for('checkout'))
        
        subtotal = sum(item['price'] * item['quantity'] for item in cart)
        tax = subtotal * TAX_RATE
        delivery_fee = DELIVERY_FEE
        
        # Calculate tip
        tip = 0
        if tip_percentage == 'custom' and custom_tip:
            tip = float(custom_tip)
        elif tip_percentage and tip_percentage != 'no_tip':
            tip_percent = float(tip_percentage.replace('%', '')) / 100
            tip = subtotal * tip_percent
        
        total = subtotal + tax + delivery_fee + tip
        
        # Collect allergies from all items
        allergies = []
        for item in cart:
            if item.get('allergies'):
                allergies.append(f"{item['name']}: {item['allergies']}")
        
        # Save order with delivery address
        order_id = save_order_with_address(
            session['user_id'],
            cart,
            allergies,
            round(subtotal, 2),
            round(tax, 2),
            delivery_fee,
            round(tip, 2),
            round(total, 2),
            delivery_address
        )
        
        session['cart'] = []
        session.modified = True
        session['has_new_order'] = True
        
        flash(f'Order #{order_id} placed successfully! Total: ${total:.2f}', 'success')
        return redirect(url_for('order_confirmation', order_id=order_id))
    
    subtotal = sum(item['price'] * item['quantity'] for item in cart)
    tax = subtotal * TAX_RATE
    delivery_fee = DELIVERY_FEE
    
    # Get user's default address
    user_address = ''
    if os.path.exists(USERS_CSV):
        with open(USERS_CSV, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row['user_id'] == session['user_id']:
                    user_address = row.get('address', '')
                    session['user_address'] = user_address
                    break
    
    return render_template('checkout.html', 
                         cart=cart, 
                         subtotal=round(subtotal, 2),
                         tax=round(tax, 2),
                         tax_rate=TAX_RATE * 100,
                         delivery_fee=delivery_fee,
                         user_name=session.get('user_name'),
                         user_address=user_address)

@app.route('/admin', methods=['GET', 'POST'])
def admin():
    """Admin dashboard / login"""
    if is_admin():
        return render_admin_dashboard()
    
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        if email == ADMIN_EMAIL and password == ADMIN_PASSWORD:
            session['is_admin'] = True
            session['admin_email'] = email
            flash('Welcome back, Admin!', 'success')
            return redirect(url_for('admin'))
        else:
            flash('Invalid admin credentials', 'error')
    
    return render_template('admin/login.html')

@app.route('/admin/logout')
def admin_logout():
    session.pop('is_admin', None)
    session.pop('admin_email', None)
    flash('Admin signed out', 'info')
    return redirect(url_for('admin'))

@app.route('/admin/profile', methods=['POST'])
def admin_update_profile():
    if not is_admin():
        flash('Please sign in as admin', 'error')
        return redirect(url_for('admin'))
    
    profile = load_admin_profile()
    profile['name'] = request.form.get('name', profile.get('name', '')).strip() or profile.get('name', '')
    profile['title'] = request.form.get('title', profile.get('title', '')).strip() or profile.get('title', '')
    profile['bio'] = request.form.get('bio', profile.get('bio', '')).strip() or profile.get('bio', '')

    avatar_file = request.files.get('avatar')
    if avatar_file and avatar_file.filename:
        avatar_filename = save_uploaded_image(avatar_file)
        if avatar_filename:
            profile['avatar'] = avatar_filename

    save_admin_profile(profile)
    flash('Profile updated successfully', 'success')
    return redirect(request.referrer or url_for('admin'))

@app.route('/admin/menu/add', methods=['POST'])
def admin_menu_add():
    if not is_admin():
        flash('Please sign in as admin', 'error')
        return redirect(url_for('admin'))
    
    name = request.form.get('name', '').strip()
    description = request.form.get('description', '').strip()
    price = request.form.get('price', '').strip()
    category_selected = request.form.get('category_select', '').strip()
    new_category = request.form.get('new_category', '').strip()
    category = new_category if new_category else category_selected
    image_file = request.files.get('image_file')
    
    if not all([name, description, price, category]):
        flash('Name, description, price, and category are required', 'error')
        return redirect(request.referrer or url_for('admin'))
    
    try:
        price_value = float(price)
    except ValueError:
        flash('Price must be a valid number', 'error')
        return redirect(request.referrer or url_for('admin'))
    
    image_filename = save_uploaded_image(image_file) if image_file else ''
    
    categories = get_categories()
    if category not in categories:
        categories.append(category)
        categories = save_categories(categories)
    
    items = get_menu_items()
    next_id = max([int(item['item_id']) for item in items] + [0]) + 1
    items.append({
        'item_id': str(next_id),
        'name': name,
        'description': description,
        'price': price_value,
        'category': category,
        'image': image_filename
    })
    save_menu_items(items)
    flash(f'Menu item "{name}" added successfully', 'success')
    return redirect(request.referrer or url_for('admin'))

@app.route('/admin/menu/update/<item_id>', methods=['POST'])
def admin_menu_update(item_id):
    if not is_admin():
        flash('Please sign in as admin', 'error')
        return redirect(url_for('admin'))
    
    items = get_menu_items()
    for item in items:
        if item['item_id'] == item_id:
            item['name'] = request.form.get('name', item['name']).strip()
            item['description'] = request.form.get('description', item['description']).strip()
            category_selected = request.form.get('category_select', item['category']).strip()
            new_category = request.form.get('new_category', '').strip()
            category = new_category if new_category else category_selected
            if not category:
                flash('Category is required', 'error')
                return redirect(request.referrer or url_for('admin'))
            item['category'] = category
            categories = get_categories()
            if category not in categories:
                save_categories(categories + [category])
            price = request.form.get('price', item['price'])
            try:
                item['price'] = float(price)
            except ValueError:
                flash('Price must be a valid number', 'error')
                return redirect(request.referrer or url_for('admin'))
            image_file = request.files.get('image_file')
            if image_file and image_file.filename:
                image_filename = save_uploaded_image(image_file)
                if image_filename:
                    item['image'] = image_filename
            save_menu_items(items)
            flash(f'Menu item "{item["name"]}" updated', 'success')
            break
    else:
        flash('Menu item not found', 'error')
    return redirect(request.referrer or url_for('admin'))

@app.route('/admin/menu/delete/<item_id>', methods=['POST'])
def admin_menu_delete(item_id):
    if not is_admin():
        flash('Please sign in as admin', 'error')
        return redirect(url_for('admin'))
    
    items = get_menu_items()
    filtered = [item for item in items if item['item_id'] != item_id]
    if len(filtered) == len(items):
        flash('Menu item not found', 'error')
    else:
        save_menu_items(filtered)
        flash('Menu item removed', 'info')
    return redirect(request.referrer or url_for('admin'))

@app.route('/admin/employees/add', methods=['POST'])
def admin_add_employee():
    if not is_admin():
        flash('Please sign in as admin', 'error')
        return redirect(url_for('admin'))

    first_name = request.form.get('first_name', '').strip()
    last_name = request.form.get('last_name', '').strip()
    email = request.form.get('email', '').strip()
    gender = request.form.get('gender', '').strip()
    dob = request.form.get('dob', '').strip()
    mobile = request.form.get('mobile', '').strip()
    address = request.form.get('address', '').strip()
    selected_title = request.form.get('job_title', '').strip()
    job_title_custom = request.form.get('job_title_custom', '').strip()
    job_title = job_title_custom if selected_title == '__custom__' and job_title_custom else selected_title
    notes = request.form.get('notes', '').strip()

    if not all([first_name, last_name, email]):
        flash('First name, last name, and email are required', 'error')
        return redirect(url_for('admin', section='employees'))

    try:
        employee_id = create_employee_record(
            first_name=first_name,
            last_name=last_name,
            email=email,
            gender=gender,
            dob=dob,
            mobile=mobile,
            address=address,
            job_title=job_title,
            notes=notes
        )
        flash(f'Employee {first_name} {last_name} added with ID {employee_id}', 'success')
    except sqlite3.IntegrityError:
        flash('An employee with that email already exists', 'error')

    return redirect(url_for('admin', section='employees'))

@app.route('/admin/employees/update/<employee_id>', methods=['POST'])
def admin_update_employee(employee_id):
    if not is_admin():
        flash('Please sign in as admin', 'error')
        return redirect(url_for('admin'))

    selected_title_upd = request.form.get('job_title', '').strip()
    job_title_custom_upd = request.form.get('job_title_custom', '').strip()
    job_title_final = job_title_custom_upd if selected_title_upd == '__custom__' and job_title_custom_upd else selected_title_upd

    updated = update_employee_record(
        employee_id,
        first_name=request.form.get('first_name', '').strip(),
        last_name=request.form.get('last_name', '').strip(),
        email=request.form.get('email', '').strip(),
        gender=request.form.get('gender', '').strip(),
        dob=request.form.get('dob', '').strip(),
        mobile=request.form.get('mobile', '').strip(),
        address=request.form.get('address', '').strip(),
        job_title=job_title_final,
        notes=request.form.get('notes', '').strip()
    )
    if updated:
        flash('Employee details updated', 'success')
    else:
        flash('No changes detected or invalid fields', 'info')
    return redirect(url_for('admin', section='employees'))

@app.route('/admin/employees/status/<employee_id>', methods=['POST'])
def admin_update_employee_status(employee_id):
    if not is_admin():
        flash('Please sign in as admin', 'error')
        return redirect(url_for('admin'))

    new_status = request.form.get('status', '').strip()
    if update_employee_status(employee_id, new_status):
        status_label = 'Active' if new_status == 'active' else 'Suspended'
        flash(f'Employee status set to {status_label}', 'success')
    else:
        flash('Invalid status value', 'error')
    return redirect(url_for('admin', section='employees'))

@app.route('/admin/employees/delete/<employee_id>', methods=['POST'])
def admin_delete_employee(employee_id):
    if not is_admin():
        flash('Please sign in as admin', 'error')
        return redirect(url_for('admin'))

    delete_employee_record(employee_id)
    flash(f'Employee ID {employee_id} removed from directory', 'info')
    return redirect(url_for('admin', section='employees'))

@app.route('/admin/employees/export')
def admin_export_employees():
    if not is_admin():
        flash('Please sign in as admin', 'error')
        return redirect(url_for('admin'))

    employees = get_employees()
    
    # Create PDF in memory
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.5*inch, bottomMargin=0.5*inch)
    
    # Container for the 'Flowable' objects
    elements = []
    
    # Define styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1e40af'),
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    # Title
    title = Paragraph("Employee Directory - TastyCorner", title_style)
    elements.append(title)
    elements.append(Spacer(1, 0.2*inch))
    
    # Report date
    date_style = ParagraphStyle(
        'DateStyle',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#64748b'),
        alignment=TA_CENTER,
        spaceAfter=20
    )
    report_date = Paragraph(f"Generated on: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}", date_style)
    elements.append(report_date)
    elements.append(Spacer(1, 0.3*inch))
    
    # Prepare table data
    table_data = [['ID', 'Name', 'Email', 'Phone', 'Job Title', 'Status']]
    
    for employee in employees:
        full_name = f"{employee.get('first_name', '')} {employee.get('last_name', '')}".strip()
        email = employee.get('email', 'N/A')
        mobile = employee.get('mobile', 'N/A')
        job_title = employee.get('job_title', 'N/A')
        status = employee.get('status', 'active').title()
        emp_id = employee.get('employee_id', 'N/A')
        
        # Truncate long text for table
        if len(full_name) > 20:
            full_name = full_name[:17] + '...'
        if len(email) > 25:
            email = email[:22] + '...'
        if len(job_title) > 20:
            job_title = job_title[:17] + '...'
        
        table_data.append([emp_id, full_name, email, mobile, job_title, status])
    
    # Create table
    table = Table(table_data, colWidths=[0.8*inch, 1.5*inch, 2*inch, 1.2*inch, 1.5*inch, 0.8*inch])
    
    # Style the table
    table.setStyle(TableStyle([
        # Header row
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3b82f6')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('TOPPADDING', (0, 0), (-1, 0), 12),
        
        # Data rows
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e5e7eb')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f9fafb')]),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 1), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
    ]))
    
    elements.append(table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Summary
    summary_style = ParagraphStyle(
        'SummaryStyle',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#64748b'),
        alignment=TA_LEFT
    )
    total_count = len(employees)
    active_count = sum(1 for e in employees if e.get('status', '').lower() == 'active')
    suspended_count = total_count - active_count
    
    summary_text = f"<b>Summary:</b> Total Employees: {total_count} | Active: {active_count} | Suspended: {suspended_count}"
    summary = Paragraph(summary_text, summary_style)
    elements.append(summary)
    
    # Build PDF
    doc.build(elements)
    
    # Get PDF data
    buffer.seek(0)
    pdf_data = buffer.getvalue()
    buffer.close()
    
    # Return PDF response
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f'employees_{timestamp}.pdf'
    return Response(
        pdf_data,
        mimetype='application/pdf',
        headers={'Content-Disposition': f'attachment; filename={filename}'}
    )

@app.route('/admin/orders/update/<int:order_id>', methods=['POST'])
def admin_update_order(order_id):
    if not is_admin():
        flash('Please sign in as admin', 'error')
        return redirect(url_for('admin'))
    
    status = request.form.get('status', 'pending')
    orders = get_all_orders()
    updated = False
    for order in orders:
        if int(order['order_id']) == order_id:
            order['status'] = status
            updated = True
            break
    
    if updated:
        save_orders(orders)
        flash(f'Order #{order_id} status updated to {status}', 'success')
    else:
        flash('Order not found', 'error')
    return redirect(url_for('admin'))

@app.route('/order_confirmation/<int:order_id>')
def order_confirmation(order_id):
    """Order confirmation page"""
    if 'user_id' not in session:
        flash('Please sign in', 'error')
        return redirect(url_for('signin'))
    
    # Get order details from CSV
    if os.path.exists(ORDERS_CSV):
        with open(ORDERS_CSV, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if int(row['order_id']) == order_id and row['user_id'] == session['user_id']:
                    row['items'] = json.loads(row['items'])
                    row['allergies'] = json.loads(row['allergies'])
                    return render_template('order_confirmation.html', order=row, user_name=session.get('user_name'))
    
    flash('Order not found', 'error')
    return redirect(url_for('menu'))

@app.route('/track-order/<int:order_id>')
def track_order(order_id):
    """Order tracking page for customers"""
    if 'user_id' not in session:
        flash('Please sign in to track your order', 'error')
        return redirect(url_for('signin'))
    
    # Get order details
    order = None
    customer_address = ''
    
    if os.path.exists(ORDERS_CSV):
        with open(ORDERS_CSV, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if int(row['order_id']) == order_id and row['user_id'] == session['user_id']:
                    row['items'] = json.loads(row['items'])
                    row['allergies'] = json.loads(row['allergies'])
                    order = row
                    break
    
    if not order:
        flash('Order not found', 'error')
        return redirect(url_for('orders'))
    
    # Get customer address
    if os.path.exists(USERS_CSV):
        with open(USERS_CSV, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row['user_id'] == session['user_id']:
                    customer_address = row.get('address', '')
                    break
    
    return render_template('order_tracking.html', 
                         order=order, 
                         customer_address=customer_address,
                         user_name=session.get('user_name'))

@app.route('/driver/delivery-dashboard')
def driver_delivery_dashboard():
    """Driver delivery dashboard"""
    # For now, allow any logged-in user to access (in production, check driver role)
    if 'user_id' not in session:
        flash('Please sign in', 'error')
        return redirect(url_for('signin'))
    
    # Get orders that are out for delivery or pending
    orders = get_all_orders()
    delivery_orders = [order for order in orders if order['status'] in ['out_for_delivery', 'pending']]
    user_map = get_user_map()
    
    # Get user details including addresses
    users = {}
    if os.path.exists(USERS_CSV):
        with open(USERS_CSV, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                users[row['user_id']] = {
                    'name': row['name'],
                    'address': row.get('address', ''),
                    'phone': row.get('phone', '')
                }
    
    # Add customer names and addresses to orders
    for order in delivery_orders:
        user_info = users.get(order['user_id'], {})
        order['customer_name'] = user_info.get('name', 'Guest Customer')
        # Use delivery_address from order if available, otherwise use user's default address
        order['customer_address'] = order.get('delivery_address') or user_info.get('address', '')
        order['customer_phone'] = user_info.get('phone', '')
    
    return render_template('driver/delivery_dashboard.html', 
                         orders=delivery_orders,
                         user_name=session.get('user_name'))

# API endpoint for driver to update location
@app.route('/api/driver/location', methods=['POST'])
def update_driver_location():
    """Update driver location for an order"""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.get_json()
    order_id = data.get('order_id')
    lat = data.get('lat')
    lng = data.get('lng')
    
    if not all([order_id, lat, lng]):
        return jsonify({'error': 'Missing required fields'}), 400
    
    driver_name = session.get('user_name', 'Driver')
    save_driver_location(order_id, lat, lng, driver_name)
    
    return jsonify({'success': True})

# API endpoint for customer to get driver location
@app.route('/api/tracking/<int:order_id>')
def get_tracking_info(order_id):
    """Get tracking information for an order"""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    # Verify order belongs to user
    order = None
    customer_address = ''
    if os.path.exists(ORDERS_CSV):
        with open(ORDERS_CSV, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if int(row['order_id']) == order_id and row['user_id'] == session['user_id']:
                    order = row
                    break
    
    if not order:
        return jsonify({'error': 'Order not found'}), 404
    
    # Get customer address for ETA calculation (use delivery_address from order if available)
    customer_address = order.get('delivery_address', '')
    if not customer_address and os.path.exists(USERS_CSV):
        with open(USERS_CSV, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row['user_id'] == session['user_id']:
                    customer_address = row.get('address', '')
                    break
    
    # Get driver location
    driver_location = get_driver_location(order_id)
    
    response = {
        'status': order['status'],
        'order_id': order_id,
        'delivery_address': order.get('delivery_address', '')
    }
    
    if driver_location:
        response['driver_location'] = {
            'lat': driver_location['lat'],
            'lng': driver_location['lng']
        }
        response['driver_name'] = driver_location.get('driver_name', 'Driver')
        
        # Calculate ETA (simplified - in production, use route optimization)
        # For now, just return placeholder
        response['eta'] = '15-20 min'
        response['distance'] = '2.5'
        
        # Add route if available (would be calculated from route optimization)
        # For now, just a simple line from driver to customer
        if customer_address:
            try:
                # Try to geocode customer address for route
                import requests
                geocode_url = f'http://localhost:5000/api/optimize/geocode'
                geocode_response = requests.post(geocode_url, json={'address': customer_address}, timeout=5)
                if geocode_response.ok:
                    customer_location = geocode_response.json()
                    if customer_location.get('lat') and customer_location.get('lng'):
                        response['route'] = [
                            [driver_location['lat'], driver_location['lng']],
                            [customer_location['lat'], customer_location['lng']]
                        ]
            except:
                pass
    
    return jsonify(response)

# API endpoint for driver to mark order as delivered
@app.route('/api/driver/mark-delivered/<int:order_id>', methods=['POST'])
def mark_order_delivered(order_id):
    """Mark an order as delivered"""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    orders = get_all_orders()
    updated = False
    for order in orders:
        if int(order['order_id']) == order_id:
            order['status'] = 'completed'
            updated = True
            break
    
    if updated:
        save_orders(orders)
        return jsonify({'success': True, 'message': 'Order marked as delivered'})
    else:
        return jsonify({'error': 'Order not found'}), 404

# API endpoint to update user address
@app.route('/api/user/update-address', methods=['POST'])
def update_user_address():
    """Update user's default delivery address"""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.get_json()
    new_address = data.get('address', '').strip()
    
    if not new_address:
        return jsonify({'error': 'Address is required'}), 400
    
    # Update address in users CSV
    users = []
    updated = False
    if os.path.exists(USERS_CSV):
        with open(USERS_CSV, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            users = list(reader)
        
        for user in users:
            if user['user_id'] == session['user_id']:
                user['address'] = new_address
                updated = True
                break
        
        if updated:
            with open(USERS_CSV, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['user_id', 'email', 'password_hash', 'name', 'phone', 'address', 'created_at'])
                for user in users:
                    writer.writerow([
                        user['user_id'],
                        user['email'],
                        user['password_hash'],
                        user['name'],
                        user.get('phone', ''),
                        user.get('address', ''),
                        user.get('created_at', '')
                    ])
            
            session['user_address'] = new_address
            return jsonify({'success': True, 'message': 'Address updated'})
    
    return jsonify({'error': 'User not found'}), 404

# API endpoint to check if order can be modified (30-minute grace period)
@app.route('/api/order/can-modify/<int:order_id>')
def can_modify_order(order_id):
    """Check if order can still be modified (within 30 minutes)"""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    order = None
    if os.path.exists(ORDERS_CSV):
        with open(ORDERS_CSV, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if int(row['order_id']) == order_id and row['user_id'] == session['user_id']:
                    order = row
                    break
    
    if not order:
        return jsonify({'error': 'Order not found'}), 404
    
    # Check if order status allows modification
    if order['status'] not in ['pending', 'preparing']:
        return jsonify({'can_modify': False, 'reason': 'Order status does not allow modification'})
    
    # Check if within 30-minute grace period
    try:
        order_time = datetime.strptime(order['created_at'], '%Y-%m-%d %H:%M:%S')
        time_diff = (datetime.now() - order_time).total_seconds() / 60  # minutes
        can_modify = time_diff <= 30
        remaining_time = max(0, 30 - time_diff)
        
        return jsonify({
            'can_modify': can_modify,
            'remaining_minutes': int(remaining_time),
            'reason': 'Order can be modified' if can_modify else '30-minute modification period has expired'
        })
    except Exception as e:
        return jsonify({'can_modify': False, 'reason': f'Could not parse order time: {str(e)}'})

# API endpoint to get order status
@app.route('/api/order/status/<int:order_id>')
def get_order_status(order_id):
    """Get current order status"""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    order = None
    if os.path.exists(ORDERS_CSV):
        with open(ORDERS_CSV, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if int(row['order_id']) == order_id and row['user_id'] == session['user_id']:
                    order = row
                    break
    
    if not order:
        return jsonify({'error': 'Order not found'}), 404
    
    return jsonify({
        'order_id': order_id,
        'status': order['status'],
        'created_at': order['created_at']
    })

# Route for order modification page
@app.route('/modify-order/<int:order_id>')
def modify_order(order_id):
    """Order modification page"""
    if 'user_id' not in session:
        flash('Please sign in', 'error')
        return redirect(url_for('signin'))
    
    # Check if order can be modified
    try:
        response = can_modify_order(order_id)
        if response.status_code != 200:
            data = response.get_json()
            flash(data.get('reason', 'Order cannot be modified'), 'error')
            return redirect(url_for('orders'))
        
        data = response.get_json()
        if not data.get('can_modify'):
            flash(data.get('reason', 'Order cannot be modified'), 'error')
            return redirect(url_for('orders'))
    except:
        flash('Could not verify if order can be modified', 'error')
        return redirect(url_for('orders'))
    
    # Get order details
    order = None
    if os.path.exists(ORDERS_CSV):
        with open(ORDERS_CSV, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if int(row['order_id']) == order_id and row['user_id'] == session['user_id']:
                    row['items'] = json.loads(row['items'])
                    row['allergies'] = json.loads(row['allergies'])
                    order = row
                    break
    
    if not order:
        flash('Order not found', 'error')
        return redirect(url_for('orders'))
    
    # Get user's default address
    user_address = ''
    if os.path.exists(USERS_CSV):
        with open(USERS_CSV, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row['user_id'] == session['user_id']:
                    user_address = row.get('address', '')
                    break
    
    return render_template('modify_order.html',
                         order=order,
                         user_address=user_address,
                         user_name=session.get('user_name'))

# API endpoint to modify order
@app.route('/api/order/modify/<int:order_id>', methods=['POST'])
def modify_order_api(order_id):
    """Modify an existing order"""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    # Check if order can be modified
    try:
        response = can_modify_order(order_id)
        if response.status_code != 200:
            return jsonify({'error': 'Order cannot be modified'}), 400
        data = response.get_json()
        if not data.get('can_modify'):
            return jsonify({'error': data.get('reason', 'Order cannot be modified')}), 400
    except:
        return jsonify({'error': 'Could not verify if order can be modified'}), 400
    
    # Get order
    orders = get_all_orders()
    order = None
    for o in orders:
        if int(o['order_id']) == order_id and o['user_id'] == session['user_id']:
            order = o
            break
    
    if not order:
        return jsonify({'error': 'Order not found'}), 404
    
    # Get modification data
    data = request.get_json()
    
    # Update items (simplified - in production, would handle item additions/removals)
    # For now, just update quantities
    new_items = []
    for key, value in data.items():
        if key.startswith('item_quantity_'):
            index = int(key.replace('item_quantity_', ''))
            quantity = int(value)
            if quantity > 0 and index < len(order['items']):
                item = order['items'][index].copy()
                item['quantity'] = quantity
                new_items.append(item)
    
    # Update delivery address if changed
    delivery_address = order.get('delivery_address', '')
    if data.get('delivery_address_type') == 'new' and data.get('new_delivery_address'):
        delivery_address = data.get('new_delivery_address').strip()
    elif data.get('delivery_address_type') == 'default':
        # Get user's default address
        if os.path.exists(USERS_CSV):
            with open(USERS_CSV, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row['user_id'] == session['user_id']:
                        delivery_address = row.get('address', '')
                        break
    
    if not new_items:
        return jsonify({'error': 'Order must have at least one item'}), 400
    
    # Recalculate totals
    subtotal = sum(item['price'] * item['quantity'] for item in new_items)
    tax = subtotal * TAX_RATE
    delivery_fee = DELIVERY_FEE
    tip = float(order.get('tip', 0))
    total = subtotal + tax + delivery_fee + tip
    
    # Update order
    order['items'] = new_items
    order['subtotal'] = round(subtotal, 2)
    order['tax'] = round(tax, 2)
    order['total'] = round(total, 2)
    order['delivery_address'] = delivery_address
    
    # Save orders
    save_orders(orders)
    
    return jsonify({'success': True, 'message': 'Order modified successfully'})

def get_user_orders(user_id):
    """Get all orders for a user"""
    orders = []
    if os.path.exists(ORDERS_CSV):
        with open(ORDERS_CSV, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row['user_id'] == user_id:
                    row['items'] = json.loads(row['items'])
                    row['allergies'] = json.loads(row['allergies'])
                    orders.append(row)
    # Sort by date, newest first
    orders.sort(key=lambda x: x['created_at'], reverse=True)
    return orders

@app.route('/orders')
def orders():
    """Order history page"""
    if 'user_id' not in session:
        flash('Please sign in to view your orders', 'error')
        return redirect(url_for('signin'))
    
    user_orders = get_user_orders(session['user_id'])
    return render_template('orders.html', orders=user_orders, user_name=session.get('user_name'))

@app.route('/reorder/<int:order_id>')
def reorder(order_id):
    """Quick reorder from order history"""
    if 'user_id' not in session:
        flash('Please sign in', 'error')
        return redirect(url_for('signin'))
    
    if os.path.exists(ORDERS_CSV):
        with open(ORDERS_CSV, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if int(row['order_id']) == order_id and row['user_id'] == session['user_id']:
                    items = json.loads(row['items'])
                    
                    # Add items to cart
                    if 'cart' not in session:
                        session['cart'] = []
                    
                    for item in items:
                        cart_item = {
                            'item_id': item['item_id'],
                            'name': item['name'],
                            'price': float(item['price']),
                            'quantity': item['quantity'],
                            'allergies': item.get('allergies', '')
                        }
                        session['cart'].append(cart_item)
                    
                    session.modified = True
                    flash(f'Order #{order_id} added to cart!', 'success')
                    return redirect(url_for('cart'))
    
    flash('Order not found', 'error')
    return redirect(url_for('orders'))

@app.route('/contact')
def contact():
    """Contact page"""
    return render_template('contact.html', user_name=session.get('user_name'))

@app.route('/about')
def about():
    """About page"""
    return render_template('about.html', user_name=session.get('user_name'))

@app.route('/admin/categories/add', methods=['POST'])
def admin_add_category():
    if not is_admin():
        flash('Please sign in as admin', 'error')
        return redirect(url_for('admin'))
    
    category = request.form.get('category_name', '').strip()
    if not category:
        flash('Category name is required', 'error')
        return redirect(request.referrer or url_for('admin'))
    
    categories = get_categories()
    if category in categories:
        flash('Category already exists', 'info')
    else:
        save_categories(categories + [category])
        flash(f'Category "{category}" added', 'success')
    return redirect(request.referrer or url_for('admin'))

@app.route('/driver/route-optimizer')
def route_optimizer():
    """Route optimization page for delivery drivers"""
    if 'user_id' not in session:
        flash('Please sign in to access the route optimizer', 'error')
        return redirect(url_for('signin'))
    
    # Get orders that are out for delivery or pending
    orders = get_all_orders()
    delivery_orders = [order for order in orders if order['status'] in ['out_for_delivery', 'pending']]
    user_map = get_user_map()
    
    # Get user details including addresses
    users = {}
    if os.path.exists(USERS_CSV):
        with open(USERS_CSV, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                users[row['user_id']] = {
                    'name': row['name'],
                    'address': row.get('address', ''),
                    'phone': row.get('phone', '')
                }
    
    # Add customer names and addresses to orders
    for order in delivery_orders:
        user_info = users.get(order['user_id'], {})
        order['customer_name'] = user_info.get('name', 'Guest Customer')
        order['customer_address'] = user_info.get('address', '')
        order['customer_phone'] = user_info.get('phone', '')
    
    return render_template('driver/route_optimizer.html', 
                         orders=delivery_orders,
                         user_name=session.get('user_name'))

# Proxy endpoint for route optimization API
@app.route('/api/route-optimizer/<path:endpoint>', methods=['GET', 'POST'])
def route_optimizer_api(endpoint):
    """Proxy requests to the route optimization backend"""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        backend_url = f'http://localhost:5000/api/optimize/{endpoint}'
        
        if request.method == 'POST':
            response = requests.post(backend_url, json=request.get_json(), timeout=30)
        else:
            response = requests.get(backend_url, params=request.args, timeout=30)
        
        return jsonify(response.json()), response.status_code
    except requests.exceptions.ConnectionError:
        return jsonify({
            'error': 'Route optimization server is not running',
            'message': 'Please start the route optimization server on port 5000'
        }), 503
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5001)

