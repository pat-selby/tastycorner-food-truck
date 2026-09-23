# Source Code Guide - TastyCorner Project

## What is Source Code?

**Source code** is the human-readable instructions written by programmers that tell a computer what to do. It's written in programming languages (like Python, JavaScript, HTML, CSS) and is the "recipe" that makes software work.

Think of it like:
- **Source code** = The recipe (what you write)
- **Running program** = The cooked meal (what the computer executes)

## Where is the Source Code in This Project?

Your TastyCorner project has source code in several locations:

### 🐍 **Python Backend (Main Application)**

**Location:** Root directory

**Main Files:**
- **`app.py`** - The main Flask application (1,900+ lines)
  - This is the "brain" of your application
  - Handles all routes, user authentication, orders, admin functions
  - Contains all the business logic

**What it does:**
- Runs the web server
- Handles user signup/login
- Processes orders
- Manages menu items
- Handles delivery tracking
- Admin dashboard functions

---

### 🌐 **Frontend (User Interface)**

**Location:** `templates/` directory

**HTML Templates (User Interface):**
- `templates/base.html` - Base template with navigation
- `templates/index.html` - Homepage
- `templates/menu.html` - Menu page
- `templates/cart.html` - Shopping cart
- `templates/checkout.html` - Checkout page
- `templates/order_tracking.html` - Order tracking page
- `templates/orders.html` - Order history
- `templates/modify_order.html` - Order modification page
- `templates/signin.html` - Sign in page
- `templates/signup.html` - Sign up page
- `templates/order_confirmation.html` - Order confirmation

**Admin Templates:**
- `templates/admin/dashboard.html` - Admin dashboard
- `templates/admin/login.html` - Admin login
- `templates/admin/route_optimizer.html` - Route optimizer (admin)

**Driver Templates:**
- `templates/driver/delivery_dashboard.html` - Driver delivery dashboard

**What they do:**
- Define what users see on each page
- Structure the layout and content
- Connect to backend through forms and links

---

### 🎨 **Styling (CSS)**

**Location:** `static/style.css`

**What it does:**
- Defines colors, fonts, layouts
- Makes the website look good
- Responsive design for mobile/desktop
- All the visual styling for TastyCorner

**Size:** ~6,000+ lines of CSS code

---

### ⚙️ **JavaScript (Interactive Features)**

**Location:** `static/js/` directory

**Files:**
- `static/js/delivery_dashboard.js` - Driver dashboard functionality
  - Route optimization
  - GPS tracking
  - Map interactions
  - Real-time updates

**What it does:**
- Makes pages interactive
- Handles map functionality
- Real-time location tracking
- Form submissions
- Dynamic content updates

---

### 🚚 **Route Optimization System**

**Location:** `Route Optimization/` directory

**Backend (Node.js):**
- `Route Optimization/server/index.js` - Main server
- `Route Optimization/server/routes/optimizer.js` - API routes
- `Route Optimization/server/services/routeOptimizer.js` - Core algorithm
- `Route Optimization/server/services/googleMapsService.js` - Maps integration
- `Route Optimization/server/services/geocodingService.js` - Address conversion
- `Route Optimization/server/services/weatherService.js` - Weather data
- `Route Optimization/server/services/trafficConditionsService.js` - Traffic data
- `Route Optimization/server/services/navigationService.js` - Navigation instructions
- `Route Optimization/server/services/mlRouteOptimizer.js` - Machine learning features

**Frontend (React):**
- `Route Optimization/client/src/App.js` - Main React app
- `Route Optimization/client/src/components/` - All UI components
  - RouteMap.js - Map display
  - StopList.js - Stop management
  - RouteControls.js - Route controls
  - NavigationInstructions.js - Turn-by-turn directions
  - RealTimeTracker.js - GPS tracking
  - And many more...

**What it does:**
- Optimizes delivery routes
- Provides navigation
- Real-time tracking
- Weather and traffic integration

---

## Project Structure Summary

```
Full_term_project/
│
├── app.py                          ⭐ MAIN SOURCE CODE (Python/Flask)
│
├── templates/                      📄 HTML SOURCE CODE
│   ├── base.html
│   ├── index.html
│   ├── menu.html
│   ├── checkout.html
│   ├── order_tracking.html
│   ├── modify_order.html
│   ├── admin/
│   │   ├── dashboard.html
│   │   └── route_optimizer.html
│   └── driver/
│       └── delivery_dashboard.html
│
├── static/                         🎨 CSS & JAVASCRIPT SOURCE CODE
│   ├── style.css                   (All styling)
│   └── js/
│       └── delivery_dashboard.js   (Driver functionality)
│
└── Route Optimization/              🚚 ROUTE OPTIMIZATION SOURCE CODE
    ├── server/                     (Node.js backend)
    │   ├── index.js
    │   ├── routes/optimizer.js
    │   └── services/
    │       ├── routeOptimizer.js
    │       ├── googleMapsService.js
    │       └── ...
    └── client/                     (React frontend)
        └── src/
            ├── App.js
            └── components/
                └── ...
```

---

## Key Source Code Files Explained

### 1. **app.py** (Most Important!)
- **Language:** Python
- **Lines:** ~2,000 lines
- **Purpose:** Main application logic
- **Contains:**
  - All website routes (URLs)
  - User authentication
  - Order processing
  - Admin functions
  - API endpoints
  - Database operations

### 2. **templates/*.html**
- **Language:** HTML + Jinja2 (template engine)
- **Purpose:** User interface pages
- **Contains:**
  - Page structure
  - Forms
  - Content display
  - Links between pages

### 3. **static/style.css**
- **Language:** CSS
- **Purpose:** Visual styling
- **Contains:**
  - Colors, fonts, spacing
  - Layouts
  - Animations
  - Responsive design

### 4. **static/js/delivery_dashboard.js**
- **Language:** JavaScript
- **Purpose:** Interactive features
- **Contains:**
  - Map functionality
  - Route optimization calls
  - Real-time tracking
  - User interactions

### 5. **Route Optimization/server/** (Node.js)
- **Language:** JavaScript (Node.js)
- **Purpose:** Route optimization backend
- **Contains:**
  - Route calculation algorithms
  - Google Maps integration
  - Weather/traffic services
  - API endpoints

---

## How to View Source Code

### Using a Code Editor:
1. **Visual Studio Code** (Recommended)
   - Open the project folder
   - All source files will be visible in the sidebar
   - Click any file to view/edit the code

2. **Notepad++** or **Sublime Text**
   - Open individual files to view code

3. **Python IDLE** or **PyCharm**
   - Good for Python files (app.py)

### Using Command Line:
```bash
# View Python source code
cat app.py

# View HTML template
cat templates/index.html

# View CSS
cat static/style.css
```

---

## Source Code Statistics

**Total Lines of Code (Approximate):**
- `app.py`: ~2,000 lines (Python)
- `static/style.css`: ~6,000 lines (CSS)
- `templates/`: ~3,000 lines total (HTML)
- `static/js/`: ~500 lines (JavaScript)
- `Route Optimization/`: ~10,000+ lines (JavaScript/React)

**Total:** ~20,000+ lines of source code!

---

## What Each Type of Source Code Does

### Python (app.py)
```python
@app.route('/menu')
def menu():
    """Menu page"""
    items = get_menu_items()
    return render_template('menu.html', items=items)
```
- Defines what happens when user visits `/menu`
- Gets menu items from database
- Shows the menu page

### HTML (templates/menu.html)
```html
<h1>Our Menu</h1>
{% for item in items %}
    <div class="menu-item">{{ item.name }}</div>
{% endfor %}
```
- Shows the menu title
- Displays each menu item
- Creates the page structure

### CSS (static/style.css)
```css
.menu-item {
    color: #1e3a8a;
    padding: 1rem;
    border-radius: 8px;
}
```
- Makes menu items look good
- Sets colors and spacing
- Defines visual style

### JavaScript (static/js/delivery_dashboard.js)
```javascript
function optimizeRoute() {
    // Send request to optimize route
    fetch(API_BASE_URL, { ... })
}
```
- Makes pages interactive
- Handles user actions
- Communicates with server

---

## Summary

**Source code** is the collection of files containing instructions that make your application work:

1. **`app.py`** - Main application (Python)
2. **`templates/`** - User interface pages (HTML)
3. **`static/style.css`** - Visual styling (CSS)
4. **`static/js/`** - Interactive features (JavaScript)
5. **`Route Optimization/`** - Route optimization system (Node.js/React)

All of these files together make up your **TastyCorner** application!

