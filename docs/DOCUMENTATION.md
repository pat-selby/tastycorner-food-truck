# TastyCorner - Complete Application Documentation

## Table of Contents

1. [Overview](#overview)
2. [Features](#features)
3. [Architecture](#architecture)
4. [Installation & Setup](#installation--setup)
5. [Configuration](#configuration)
6. [User Guide](#user-guide)
7. [Admin Guide](#admin-guide)
8. [API Reference](#api-reference)
9. [Data Models](#data-models)
10. [Project Structure](#project-structure)
11. [Development Guide](#development-guide)
12. [Deployment](#deployment)
13. [Troubleshooting](#troubleshooting)
14. [Future Enhancements](#future-enhancements)

---

## Overview

**TastyCorner** is a comprehensive restaurant management web application built with Flask (Python backend) and modern HTML/CSS/JavaScript (frontend). The application provides a complete solution for restaurant operations, including customer ordering, menu management, order processing, employee management, and administrative analytics.

### Key Information

- **Application Name:** TastyCorner
- **Tagline:** "Where Every Bite Tells a Story"
- **Framework:** Flask 3.0.0
- **Python Version:** 3.8+
- **Database:** CSV files (users, orders, menu) + SQLite (employees)
- **Frontend:** Vanilla HTML/CSS/JavaScript with Jinja2 templates

---

## Features

### Customer Features

1. **User Authentication**
   - User registration with email, password, name, phone, and address
   - Secure password hashing using Werkzeug
   - Session-based authentication
   - User profile management

2. **Menu Browsing**
   - Browse menu items organized by categories
   - Search functionality (by name or description)
   - Category filtering
   - Responsive menu display with images

3. **Shopping Cart**
   - Add items to cart with quantity selection
   - Allergy information tracking per item
   - Cart management (add, remove items)
   - Real-time subtotal calculation

4. **Wishlist**
   - Save favorite items for later
   - Quick add to cart from wishlist
   - Persistent wishlist per user session

5. **Checkout & Ordering**
   - Automatic tax calculation (Louisiana: 9.45%)
   - Delivery fee calculation ($5.99)
   - Flexible tip selection:
     - Preset percentages: 2%, 5%, 10%, 20%
     - Custom tip amount
     - No tip option
   - Order confirmation page
   - Order history tracking

6. **Order Management**
   - View order history
   - Order details with items, allergies, and pricing
   - Quick reorder functionality
   - Order status tracking

### Admin Features

1. **Dashboard Overview**
   - Real-time statistics:
     - Total orders and revenue
     - Pending/completed orders
     - Average order value
     - Average tip amount
     - Top-selling items
     - Category sales breakdown
   - Interactive charts and graphs
   - Recent activity feed
   - New order alerts

2. **Menu Management**
   - Add new menu items
   - Edit existing items
   - Delete menu items
   - Image upload for menu items
   - Category management
   - Search and filter menu items

3. **Order Management**
   - View all orders
   - Update order status (pending, preparing, out_for_delivery, completed, cancelled)
   - Search orders by ID, customer, or date
   - Filter by order status
   - Order details with customer information

4. **Employee Management**
   - Add new employees
   - Employee directory with comprehensive information:
     - Employee ID (auto-generated 6-digit)
     - Personal information (name, email, phone, address, DOB, gender)
     - Job title and role
     - Status (active/suspended)
     - Notes and additional information
   - Search and filter employees
   - Update employee information
   - Suspend/activate employees
   - Delete employees
   - Export employee directory as PDF

5. **Analytics & Reports**
   - Sales analytics:
     - Daily, weekly, monthly sales charts
     - Category-wise sales breakdown
     - Top-selling items
   - Customer analytics:
     - New vs. returning customers
     - Customer distribution charts
   - Order analytics:
     - Orders by status
     - Busiest hours
     - Average order value trends
   - Employee analytics:
     - Employee count and status
     - Role distribution
     - Profile completion rate

6. **Admin Profile**
   - Customizable admin profile
   - Profile picture upload
   - Name, title, and bio customization

---

## Architecture

### Technology Stack

**Backend:**
- Flask 3.0.0 - Web framework
- Werkzeug 3.0.1 - Security utilities (password hashing)
- ReportLab 4.0.7 - PDF generation
- SQLite3 - Employee database
- CSV - Data storage (users, orders, menu)

**Frontend:**
- HTML5 - Semantic markup
- CSS3 - Modern styling with Flexbox/Grid
- JavaScript (ES6+) - Vanilla JS, no frameworks
- Jinja2 - Template engine
- Material Symbols - Icon library

### Data Storage

1. **CSV Files** (`data/` directory):
   - `users.csv` - User accounts
   - `orders.csv` - Order history
   - `menu.csv` - Menu items
   - `categories.csv` - Menu categories
   - `admin_profile.json` - Admin profile data

2. **SQLite Database**:
   - `employees.db` - Employee directory

### Security Features

- Password hashing using Werkzeug's `generate_password_hash` and `check_password_hash`
- Session-based authentication
- Secure file upload handling
- Admin authentication with credentials check
- Input validation and sanitization

---

## Installation & Setup

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Step-by-Step Installation

1. **Clone or download the project**
   ```bash
   cd res
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

   This will install:
   - Flask==3.0.0
   - Werkzeug==3.0.1
   - python-dotenv==1.0.0
   - reportlab==4.0.7

3. **Initialize data directories**
   - The application automatically creates the `data/` directory and initializes CSV files on first run
   - Sample menu items are automatically added if `menu.csv` doesn't exist

4. **Configure the application** (see Configuration section)

5. **Run the application**
   ```bash
   python app.py
   ```

6. **Access the application**
   - Open your browser and navigate to: `http://localhost:5000`

---

## Configuration

### Environment Variables

The application supports the following environment variables (optional):

- `ADMIN_EMAIL` - Admin login email (default: `admin@tastycorner.com`)
- `ADMIN_PASSWORD` - Admin login password (default: `admin123`)

**Setting environment variables:**

**Windows (PowerShell):**
```powershell
$env:ADMIN_EMAIL="your-admin@email.com"
$env:ADMIN_PASSWORD="your-secure-password"
python app.py
```

**Linux/Mac:**
```bash
export ADMIN_EMAIL="your-admin@email.com"
export ADMIN_PASSWORD="your-secure-password"
python app.py
```

### Application Configuration (app.py)

Key configuration constants in `app.py`:

```python
# Tax and fees
TAX_RATE = 0.0945  # 9.45% (Louisiana state + local average)
DELIVERY_FEE = 5.99

# Secret key (IMPORTANT: Change in production!)
app.secret_key = 'your-secret-key-change-this-in-production'

# Upload settings
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
UPLOAD_FOLDER = 'static/images'
```

### Production Checklist

Before deploying to production:

1. **Change the secret key:**
   ```python
   import secrets
   app.secret_key = secrets.token_hex(32)
   ```

2. **Set secure admin credentials** via environment variables

3. **Configure proper file permissions** for the `data/` directory

4. **Set up proper logging** (add logging configuration)

5. **Use a production WSGI server** (e.g., Gunicorn, uWSGI)

6. **Enable HTTPS** for secure connections

7. **Configure database backups** for CSV files and SQLite database

---

## User Guide

### Creating an Account

1. Navigate to the homepage
2. Click "Sign Up" in the navigation
3. Fill in the registration form:
   - Full Name
   - Email Address
   - Phone Number
   - Delivery Address
   - Password
4. Click "Sign Up"
5. You'll be redirected to the sign-in page

### Browsing the Menu

1. Click "Menu" in the navigation
2. Use the search bar to find specific items
3. Click category buttons to filter by category
4. View item details, prices, and images

### Adding Items to Cart

1. Browse the menu
2. Click on a menu item
3. Select quantity
4. (Optional) Add allergy information
5. Click "Add to Cart"
6. Item is added to your cart

### Managing Your Cart

1. Click "Cart" in the navigation (shows item count badge)
2. Review items in your cart
3. Remove items if needed
4. Click "Proceed to Checkout"

### Checkout Process

1. Review your order summary
2. Select tip option:
   - Preset percentage (2%, 5%, 10%, 20%)
   - Custom amount
   - No tip
3. Review final total (includes subtotal, tax, delivery fee, and tip)
4. Click "Place Order"
5. You'll see an order confirmation page with your order ID

### Using Wishlist

1. Browse the menu
2. Click the heart icon on any menu item
3. Item is added to your wishlist
4. Access wishlist from navigation
5. Add items from wishlist to cart with one click
6. Remove items from wishlist as needed

### Viewing Order History

1. Click "Orders" in the navigation
2. View all your past orders
3. Click "Reorder" to quickly add items from a previous order to your cart
4. View order details including items, allergies, and pricing

### Signing Out

1. Click on your profile menu (top right)
2. Click "Sign Out"
3. You'll be signed out and redirected to the homepage

---

## Admin Guide

### Admin Login

1. Navigate to `/admin`
2. Enter admin credentials:
   - Email: `admin@tastycorner.com` (or your configured email)
   - Password: `admin123` (or your configured password)
3. Click "Sign In"
4. You'll be redirected to the admin dashboard

### Dashboard Overview

The admin dashboard provides several sections:

1. **Overview Section**
   - Key metrics and statistics
   - Sales charts (daily, weekly, monthly)
   - Top-selling items
   - Customer analytics
   - Recent activity feed

2. **Menu Management Section**
   - View all menu items
   - Search and filter menu items
   - Add, edit, or delete items
   - Manage categories

3. **Orders Section**
   - View all orders
   - Search and filter orders
   - Update order status
   - View order details

4. **Employees Section**
   - Employee directory
   - Add, edit, or delete employees
   - Search and filter employees
   - Export employee directory as PDF

5. **Components Section**
   - Admin profile management
   - Category management

### Managing Menu Items

**Adding a Menu Item:**

1. Go to Menu Management section
2. Click "Add New Item"
3. Fill in the form:
   - Name
   - Description
   - Price
   - Category (select existing or create new)
   - Image (upload file)
4. Click "Add Item"

**Editing a Menu Item:**

1. Find the item in the menu list
2. Click "Edit"
3. Modify the fields
4. Click "Update Item"

**Deleting a Menu Item:**

1. Find the item in the menu list
2. Click "Delete"
3. Confirm deletion

### Managing Orders

**Viewing Orders:**

1. Go to Orders section
2. View all orders with customer information
3. Use search to find specific orders
4. Filter by status

**Updating Order Status:**

1. Find the order in the list
2. Select new status from dropdown
3. Click "Update Status"
4. Status options:
   - Pending
   - Preparing
   - Out for Delivery
   - Completed
   - Cancelled

### Managing Employees

**Adding an Employee:**

1. Go to Employees section
2. Click "Add Employee"
3. Fill in required fields:
   - First Name (required)
   - Last Name (required)
   - Email (required, must be unique)
4. Fill in optional fields:
   - Gender
   - Date of Birth
   - Mobile Phone
   - Address
   - Job Title (select from dropdown or enter custom)
   - Notes
5. Click "Add Employee"
6. Employee ID is automatically generated (6-digit number)

**Editing an Employee:**

1. Find the employee in the directory
2. Click "Edit"
3. Modify the fields
4. Click "Update Employee"

**Managing Employee Status:**

1. Find the employee
2. Select status: Active or Suspended
3. Click "Update Status"

**Deleting an Employee:**

1. Find the employee
2. Click "Delete"
3. Confirm deletion

**Exporting Employee Directory:**

1. Go to Employees section
2. Click "Export PDF"
3. A PDF file will be downloaded with all employee information

### Managing Categories

1. Go to Components section
2. Enter new category name
3. Click "Add Category"
4. Categories are automatically synced with menu items

### Admin Profile Management

1. Go to Components section
2. Scroll to Admin Profile
3. Update:
   - Name
   - Title
   - Bio
   - Avatar (upload image)
4. Click "Update Profile"

---

## API Reference

### Public Routes

#### `GET /`
- **Description:** Homepage
- **Response:** Renders `index.html`

#### `GET /signup`
- **Description:** User registration page
- **Response:** Renders `signup.html`

#### `POST /signup`
- **Description:** Create new user account
- **Form Data:**
  - `email` (required)
  - `password` (required)
  - `name` (required)
  - `phone` (required)
  - `address` (required)
- **Response:** Redirects to signin page on success

#### `GET /signin`
- **Description:** User login page
- **Response:** Renders `signin.html`

#### `POST /signin`
- **Description:** Authenticate user
- **Form Data:**
  - `email` (required)
  - `password` (required)
- **Response:** Redirects to menu on success, or back to signin on failure

#### `GET /signout`
- **Description:** Sign out current user
- **Response:** Clears session and redirects to homepage

#### `GET /menu`
- **Description:** Menu browsing page
- **Query Parameters:**
  - `search` - Search query (optional)
  - `category` - Category filter (optional)
- **Response:** Renders `menu.html` with filtered items

#### `GET /cart`
- **Description:** Shopping cart page
- **Authentication:** Required
- **Response:** Renders `cart.html`

#### `POST /cart`
- **Description:** Add item to cart
- **Authentication:** Required
- **Form Data:**
  - `item_id` (required)
  - `quantity` (required)
  - `allergies` (optional)
- **Response:** Redirects to menu

#### `GET /remove_from_cart/<int:index>`
- **Description:** Remove item from cart
- **Authentication:** Required
- **Response:** Redirects to cart

#### `GET /wishlist`
- **Description:** Wishlist page
- **Authentication:** Required
- **Response:** Renders `wishlist.html`

#### `POST /wishlist`
- **Description:** Add item to wishlist
- **Authentication:** Required
- **Form Data:**
  - `item_id` (required)
- **Response:** Redirects to menu

#### `GET /remove_from_wishlist/<int:index>`
- **Description:** Remove item from wishlist
- **Authentication:** Required
- **Response:** Redirects to wishlist

#### `GET /add_wishlist_to_cart/<int:index>`
- **Description:** Add wishlist item to cart
- **Authentication:** Required
- **Response:** Redirects to wishlist

#### `GET /checkout`
- **Description:** Checkout page
- **Authentication:** Required
- **Response:** Renders `checkout.html`

#### `POST /checkout`
- **Description:** Place order
- **Authentication:** Required
- **Form Data:**
  - `tip_percentage` - Tip percentage or 'custom' or 'no_tip'
  - `custom_tip` - Custom tip amount (if tip_percentage is 'custom')
- **Response:** Redirects to order confirmation

#### `GET /order_confirmation/<int:order_id>`
- **Description:** Order confirmation page
- **Authentication:** Required
- **Response:** Renders `order_confirmation.html`

#### `GET /orders`
- **Description:** User order history
- **Authentication:** Required
- **Response:** Renders `orders.html`

#### `GET /reorder/<int:order_id>`
- **Description:** Quick reorder from order history
- **Authentication:** Required
- **Response:** Adds items to cart and redirects to cart

#### `GET /contact`
- **Description:** Contact page
- **Response:** Renders `contact.html`

#### `GET /about`
- **Description:** About page
- **Response:** Renders `about.html`

### Admin Routes

#### `GET /admin`
- **Description:** Admin dashboard or login page
- **Response:** Renders admin dashboard if authenticated, else login page

#### `POST /admin`
- **Description:** Admin login
- **Form Data:**
  - `email` (required)
  - `password` (required)
- **Response:** Redirects to admin dashboard on success

#### `GET /admin/logout`
- **Description:** Admin logout
- **Response:** Clears admin session and redirects to admin login

#### `POST /admin/profile`
- **Description:** Update admin profile
- **Authentication:** Admin required
- **Form Data:**
  - `name` (optional)
  - `title` (optional)
  - `bio` (optional)
  - `avatar` (file upload, optional)
- **Response:** Redirects back to admin dashboard

#### `POST /admin/menu/add`
- **Description:** Add menu item
- **Authentication:** Admin required
- **Form Data:**
  - `name` (required)
  - `description` (required)
  - `price` (required)
  - `category_select` or `new_category` (required)
  - `image_file` (file upload, optional)
- **Response:** Redirects back to admin dashboard

#### `POST /admin/menu/update/<item_id>`
- **Description:** Update menu item
- **Authentication:** Admin required
- **Form Data:** Same as add menu item
- **Response:** Redirects back to admin dashboard

#### `POST /admin/menu/delete/<item_id>`
- **Description:** Delete menu item
- **Authentication:** Admin required
- **Response:** Redirects back to admin dashboard

#### `POST /admin/orders/update/<int:order_id>`
- **Description:** Update order status
- **Authentication:** Admin required
- **Form Data:**
  - `status` (required) - One of: pending, preparing, out_for_delivery, completed, cancelled
- **Response:** Redirects back to admin dashboard

#### `POST /admin/employees/add`
- **Description:** Add employee
- **Authentication:** Admin required
- **Form Data:**
  - `first_name` (required)
  - `last_name` (required)
  - `email` (required, unique)
  - `gender` (optional)
  - `dob` (optional)
  - `mobile` (optional)
  - `address` (optional)
  - `job_title` or `job_title_custom` (optional)
  - `notes` (optional)
- **Response:** Redirects to employees section

#### `POST /admin/employees/update/<employee_id>`
- **Description:** Update employee
- **Authentication:** Admin required
- **Form Data:** Same as add employee
- **Response:** Redirects to employees section

#### `POST /admin/employees/status/<employee_id>`
- **Description:** Update employee status
- **Authentication:** Admin required
- **Form Data:**
  - `status` (required) - 'active' or 'suspended'
- **Response:** Redirects to employees section

#### `POST /admin/employees/delete/<employee_id>`
- **Description:** Delete employee
- **Authentication:** Admin required
- **Response:** Redirects to employees section

#### `GET /admin/employees/export`
- **Description:** Export employee directory as PDF
- **Authentication:** Admin required
- **Response:** PDF file download

#### `POST /admin/categories/add`
- **Description:** Add menu category
- **Authentication:** Admin required
- **Form Data:**
  - `category_name` (required)
- **Response:** Redirects back to admin dashboard

---

## Data Models

### User Model (CSV: `users.csv`)

| Field | Type | Description |
|-------|------|-------------|
| user_id | Integer | Unique user identifier (auto-increment) |
| email | String | User email (unique) |
| password_hash | String | Hashed password (Werkzeug) |
| name | String | User's full name |
| phone | String | Phone number |
| address | String | Delivery address |
| created_at | String | Account creation timestamp |

### Order Model (CSV: `orders.csv`)

| Field | Type | Description |
|-------|------|-------------|
| order_id | Integer | Unique order identifier (auto-increment) |
| user_id | String | Reference to user_id |
| items | JSON | Array of order items with quantity, price, name |
| allergies | JSON | Array of allergy information per item |
| subtotal | Float | Order subtotal |
| tax | Float | Tax amount (9.45%) |
| delivery_fee | Float | Delivery fee ($5.99) |
| tip | Float | Tip amount |
| total | Float | Total order amount |
| status | String | Order status (pending, preparing, out_for_delivery, completed, cancelled) |
| created_at | String | Order creation timestamp |

### Menu Item Model (CSV: `menu.csv`)

| Field | Type | Description |
|-------|------|-------------|
| item_id | String | Unique item identifier |
| name | String | Item name |
| description | String | Item description |
| price | Float | Item price |
| category | String | Menu category |
| image | String | Image filename |

### Employee Model (SQLite: `employees` table)

| Field | Type | Description |
|-------|------|-------------|
| id | Integer | Primary key (auto-increment) |
| employee_id | String | Unique 6-digit employee ID |
| first_name | String | Employee first name |
| last_name | String | Employee last name |
| email | String | Email address (unique) |
| gender | String | Gender |
| dob | String | Date of birth |
| mobile | String | Mobile phone number |
| address | String | Address |
| job_title | String | Job title/role |
| notes | String | Additional notes |
| status | String | Status (active/suspended) |
| created_at | String | Record creation timestamp |

### Category Model (CSV: `categories.csv`)

| Field | Type | Description |
|-------|------|-------------|
| category | String | Category name (unique) |

---

## Project Structure

```
res/
├── app.py                          # Main Flask application
├── requirements.txt                # Python dependencies
├── README.md                       # Basic project information
├── QUICKSTART.md                   # Quick start guide
├── FRONTEND_DEVELOPER_GUIDE.md    # Frontend development guide
├── DOCUMENTATION.md                # This file
│
├── data/                           # Data storage directory
│   ├── users.csv                   # User accounts
│   ├── orders.csv                  # Order history
│   ├── menu.csv                    # Menu items
│   ├── categories.csv              # Menu categories
│   ├── admin_profile.json          # Admin profile data
│   └── employees.db                # SQLite employee database
│
├── static/                         # Static files
│   ├── style.css                   # Main stylesheet
│   └── images/                     # Image assets
│       ├── fav.png                 # Logo
│       ├── hero-background.jpg     # Hero background
│       └── [menu-item-images]      # Menu item images
│
└── templates/                      # HTML templates
    ├── base.html                   # Base template (navbar, footer)
    ├── index.html                  # Homepage
    ├── signup.html                 # User registration
    ├── signin.html                 # User login
    ├── menu.html                   # Menu page
    ├── cart.html                   # Shopping cart
    ├── checkout.html               # Checkout page
    ├── order_confirmation.html     # Order confirmation
    ├── orders.html                 # Order history
    ├── wishlist.html               # Wishlist
    ├── about.html                  # About page
    ├── contact.html                # Contact page
    └── admin/                      # Admin templates
        ├── base_admin.html         # Admin base template
        ├── login.html              # Admin login
        ├── dashboard.html          # Admin dashboard
        └── components.html         # Admin components
```

---

## Development Guide

### Adding a New Route

1. **Define the route in `app.py`:**
   ```python
   @app.route('/your-route')
   def your_function():
       # Your logic here
       return render_template('your_template.html')
   ```

2. **Create the template** (if needed):
   ```html
   {% extends "base.html" %}
   {% block title %}Your Page - TastyCorner{% endblock %}
   {% block content %}
   <!-- Your content -->
   {% endblock %}
   ```

3. **Add navigation link** (if needed) in `templates/base.html`

### Adding a New Menu Item Programmatically

```python
items = get_menu_items()
items.append({
    'item_id': str(len(items) + 1),
    'name': 'New Item',
    'description': 'Item description',
    'price': 12.99,
    'category': 'Main Course',
    'image': 'new-item.jpg'
})
save_menu_items(items)
```

### Modifying Tax Rate or Delivery Fee

Edit constants in `app.py`:
```python
TAX_RATE = 0.0945  # Change to your tax rate
DELIVERY_FEE = 5.99  # Change to your delivery fee
```

### Adding New Order Status

1. Update status options in `admin/dashboard.html`
2. Update status filter in admin dashboard
3. Add status handling in order update route

### Database Migration (CSV to SQL)

The application is designed to be easily migrated to SQL:

1. Create SQL database schema
2. Write migration script to import CSV data
3. Update data access functions in `app.py`
4. Test thoroughly before switching

---

## Deployment

### Production Deployment Checklist

1. **Environment Setup:**
   - Set `FLASK_ENV=production`
   - Configure proper secret key
   - Set admin credentials via environment variables

2. **WSGI Server:**
   - Use Gunicorn or uWSGI instead of Flask development server
   - Example with Gunicorn:
     ```bash
     pip install gunicorn
     gunicorn -w 4 -b 0.0.0.0:8000 app:app
     ```

3. **Reverse Proxy:**
   - Use Nginx or Apache as reverse proxy
   - Configure SSL/TLS certificates
   - Enable HTTPS

4. **File Permissions:**
   - Ensure proper permissions for `data/` directory
   - Configure upload directory permissions

5. **Backup Strategy:**
   - Regular backups of CSV files
   - SQLite database backups
   - Image file backups

6. **Monitoring:**
   - Set up application monitoring
   - Configure error logging
   - Monitor disk space for uploads

### Docker Deployment (Optional)

Create a `Dockerfile`:
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:8000", "app:app"]
```

---

## Troubleshooting

### Common Issues

**Issue: "Module not found" error**
- **Solution:** Run `pip install -r requirements.txt` to install all dependencies

**Issue: Port 5000 already in use**
- **Solution:** Change port in `app.py`:
  ```python
  app.run(debug=True, port=5001)
  ```

**Issue: Images not showing**
- **Solution:** 
  - Verify images are in `static/images/` directory
  - Check image filenames match menu.csv entries
  - Ensure proper file permissions

**Issue: CSV file errors**
- **Solution:**
  - Check file permissions
  - Verify CSV format is correct
  - Ensure data directory exists

**Issue: Admin login not working**
- **Solution:**
  - Check environment variables are set correctly
  - Verify default credentials if not using environment variables
  - Check session storage

**Issue: PDF export not working**
- **Solution:**
  - Verify ReportLab is installed: `pip install reportlab`
  - Check file permissions for data directory

### Debug Mode

Enable debug mode for development:
```python
if __name__ == '__main__':
    app.run(debug=True)
```

**Note:** Never use `debug=True` in production!

---

## Future Enhancements

### Planned Features

1. **Payment Integration**
   - Real Stripe payment processing
   - Multiple payment methods
   - Payment history

2. **Database Migration**
   - Migrate from CSV to PostgreSQL/MySQL
   - Improved data integrity
   - Better query performance

3. **Email Notifications**
   - Order confirmation emails
   - Order status update emails
   - Password reset emails

4. **Order Tracking**
   - Real-time order status updates
   - Delivery tracking
   - Estimated delivery time

5. **Worker Dashboard**
   - Kitchen staff interface
   - Order queue management
   - Preparation status updates

6. **Delivery Driver Interface**
   - Driver login
   - Delivery assignments
   - Route optimization
   - Delivery confirmation

7. **Advanced Analytics**
   - Revenue forecasting
   - Inventory management
   - Customer insights
   - Performance metrics

8. **Mobile App**
   - Native mobile applications
   - Push notifications
   - Mobile-optimized experience

9. **Inventory Management**
   - Stock tracking
   - Low stock alerts
   - Supplier management

10. **Customer Reviews**
    - Rating system
    - Review management
    - Feedback collection

---

## License

This project is for educational purposes.

---

## Support

For issues, questions, or contributions:
- Check the troubleshooting section
- Review the code comments
- Consult the frontend developer guide for UI-related questions

---

**Last Updated:** 2024  
**Version:** 1.0  
**Application:** TastyCorner - Where Every Bite Tells a Story

