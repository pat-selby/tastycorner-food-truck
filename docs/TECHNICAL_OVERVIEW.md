# Technical Overview - TastyCorner Project

## 🏗️ Architecture Overview

TastyCorner is a **full-stack web application** built with multiple technologies working together to create a complete food delivery management system.

### System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    CLIENT (Browser)                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │   Customer   │  │   Driver     │  │    Admin     │  │
│  │   Interface  │  │   Dashboard  │  │   Dashboard  │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  │
└─────────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────┐
│              FLASK BACKEND (Python)                      │
│  ┌──────────────────────────────────────────────────┐   │
│  │  app.py - Main Application Server                 │   │
│  │  - User Authentication                           │   │
│  │  - Order Management                              │   │
│  │  - Admin Functions                               │   │
│  │  - API Endpoints                                 │   │
│  └──────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────┐
│         ROUTE OPTIMIZATION BACKEND (Node.js)             │
│  ┌──────────────────────────────────────────────────┐   │
│  │  Route Optimization Server                       │   │
│  │  - Route Calculation Algorithms                  │   │
│  │  - Google Maps Integration                       │   │
│  │  - Weather & Traffic Services                    │   │
│  │  - Machine Learning Features                     │   │
│  └──────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────┐
│                    DATA STORAGE                          │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐            │
│  │   CSV    │  │   JSON   │  │   SQLite  │            │
│  │  Files   │  │  Files   │  │   DB      │            │
│  └──────────┘  └──────────┘  └──────────┘            │
└─────────────────────────────────────────────────────────┘
```

---

## 🔧 Technology Stack

### Backend Technologies

#### 1. **Flask (Python)**
- **Version:** Flask 3.0.0
- **Purpose:** Main web application framework
- **What it does:**
  - Handles HTTP requests/responses
  - Manages user sessions
  - Serves HTML templates
  - Provides REST API endpoints
  - Handles authentication

**Key Features Used:**
- Session management
- Template rendering (Jinja2)
- Request routing
- Flash messages
- File uploads

#### 2. **Node.js + Express**
- **Location:** `Route Optimization/server/`
- **Purpose:** Route optimization microservice
- **What it does:**
  - Runs route optimization algorithms
  - Integrates with Google Maps API
  - Provides geocoding services
  - Handles weather/traffic data
  - Machine learning route optimization

**Key Features:**
- RESTful API
- CORS support
- Express routing
- External API integration

### Frontend Technologies

#### 1. **HTML5 + Jinja2 Templates**
- **Purpose:** Page structure and content
- **Template Engine:** Jinja2 (Flask's templating)
- **Features:**
  - Dynamic content rendering
  - Template inheritance
  - Form handling
  - Conditional rendering

#### 2. **CSS3**
- **File:** `static/style.css`
- **Lines:** ~6,000+
- **Features:**
  - Responsive design (mobile-first)
  - CSS Grid & Flexbox layouts
  - Animations and transitions
  - Custom properties (CSS variables)
  - Glassmorphism effects
  - Gradient backgrounds

#### 3. **JavaScript (Vanilla ES6+)**
- **Files:** `static/js/delivery_dashboard.js`
- **Purpose:** Client-side interactivity
- **Features:**
  - DOM manipulation
  - Fetch API for HTTP requests
  - Geolocation API
  - Event handling
  - Async/await patterns

#### 4. **React.js** (Route Optimization)
- **Location:** `Route Optimization/client/src/`
- **Purpose:** Advanced route optimization UI
- **Features:**
  - Component-based architecture
  - State management
  - React Hooks
  - Real-time updates

### Mapping & Location Services

#### 1. **Leaflet.js**
- **Purpose:** Interactive maps
- **Used in:**
  - Driver dashboard
  - Customer order tracking
  - Route visualization
- **Features:**
  - OpenStreetMap tiles
  - Custom markers
  - Polylines for routes
  - Map interactions

#### 2. **Google Maps API**
- **Purpose:** Advanced mapping features
- **Services Used:**
  - Geocoding API (address → coordinates)
  - Directions API (route calculation)
  - Places API (parking locations)
  - Distance Matrix API

### Data Storage

#### 1. **CSV Files**
- **Location:** `data/` directory
- **Files:**
  - `users.csv` - User accounts
  - `orders.csv` - Order history
  - `menu.csv` - Menu items
  - `categories.csv` - Food categories
- **Why CSV:**
  - Simple, human-readable
  - Easy to backup
  - No database setup required
  - Can migrate to SQL later

#### 2. **SQLite Database**
- **File:** `data/employees.db`
- **Purpose:** Employee management
- **Schema:**
  - Employees table with full CRUD operations
  - Status tracking (active/suspended)

#### 3. **JSON Files**
- **Files:**
  - `data/admin_profile.json` - Admin profile data
  - `data/driver_locations.json` - Real-time driver locations
- **Purpose:** Configuration and real-time data

---

## 🧮 Algorithms & Logic

### 1. Route Optimization Algorithm

**Location:** `Route Optimization/server/services/routeOptimizer.js`

**Algorithm Type:** Hybrid Nearest Neighbor with Priority Weighting

**How it works:**

```javascript
1. Calculate distance matrix between all locations
2. Phase 1: Select closest stop first (pure distance)
3. Phase 2: For remaining stops, use weighted scoring:
   - Distance (50% weight)
   - Priority level (affects score)
   - Time windows (penalties)
   - Urgency flags (50% score reduction)
4. Select best route from multiple strategies
5. Calculate vehicle + walking distances
6. Return optimized route with statistics
```

**Strategies Used:**
- Nearest Neighbor (greedy)
- Priority-based optimization
- Time-window optimization
- ML-based optimization (if model available)

**Complexity:** O(n²) for distance matrix, O(n log n) for sorting

### 2. Distance Calculations

**Haversine Formula:**
```javascript
distance = 2 * R * arcsin(√(sin²(Δlat/2) + cos(lat1) * cos(lat2) * sin²(Δlon/2)))
```
- Calculates great-circle distance between two points
- Accounts for Earth's curvature
- Used for initial distance estimates

**Road Distance Multipliers:**
- Vehicle routes: 1.3x multiplier (accounts for roads)
- Walking routes: 1.1x multiplier (more direct)

### 3. Real-Time Location Tracking

**Technology:** Web Geolocation API

**Implementation:**
```javascript
navigator.geolocation.watchPosition(
  (position) => {
    // Update location every 5 seconds
    // Send to server
    // Update map marker
  },
  { enableHighAccuracy: true }
)
```

**Update Frequency:** Every 5 seconds
**Accuracy:** High accuracy GPS mode

### 4. Order Modification Grace Period

**Logic:**
```python
1. Get order creation time
2. Calculate time difference: now - order_time
3. Check if ≤ 30 minutes
4. Check order status (must be 'pending' or 'preparing')
5. Allow modification if both conditions met
```

**Time Calculation:**
- Uses Python `datetime` module
- Converts to minutes for comparison
- Returns remaining time to user

---

## 🔌 API Architecture

### Flask API Endpoints

**Base URL:** `http://localhost:5001`

#### User Management
- `POST /signup` - Create new user
- `POST /signin` - User login
- `GET /signout` - User logout

#### Order Management
- `GET /menu` - Browse menu
- `POST /cart` - Add to cart
- `GET /cart` - View cart
- `POST /checkout` - Place order
- `GET /orders` - Order history
- `GET /track-order/<id>` - Track order
- `GET /modify-order/<id>` - Modify order page
- `POST /api/order/modify/<id>` - Modify order API

#### Delivery & Tracking
- `GET /driver/delivery-dashboard` - Driver dashboard
- `POST /api/driver/location` - Update driver location
- `GET /api/tracking/<order_id>` - Get tracking info
- `POST /api/driver/mark-delivered/<id>` - Mark delivered

#### Address Management
- `POST /api/user/update-address` - Update default address

#### Order Status
- `GET /api/order/can-modify/<id>` - Check modification eligibility
- `GET /api/order/status/<id>` - Get order status

#### Admin
- `GET /admin` - Admin dashboard
- `POST /admin/orders/update/<id>` - Update order status
- `GET /admin/route-optimizer` - Route optimizer

### Route Optimization API

**Base URL:** `http://localhost:5000/api/optimize`

#### Route Operations
- `POST /` - Optimize route
- `POST /reoptimize` - Re-optimize from current location
- `POST /ml-optimize` - ML-based optimization

#### Geocoding
- `POST /geocode` - Convert address to coordinates
- `POST /geocode/batch` - Batch geocoding
- `GET /geocode/autocomplete` - Address autocomplete
- `POST /geocode/reverse` - Coordinates to address
- `POST /geocode/place-details` - Get place details

#### Route Information
- `POST /instructions` - Get navigation instructions
- `POST /weather` - Get weather for route
- `POST /traffic-conditions` - Get traffic data
- `POST /route-conditions` - Analyze route conditions

---

## 🔐 Security Features

### 1. Password Hashing
- **Library:** Werkzeug
- **Method:** PBKDF2 with SHA-256
- **Storage:** Hashed passwords in CSV (never plain text)

### 2. Session Management
- **Technology:** Flask sessions
- **Storage:** Server-side (encrypted cookies)
- **Features:**
  - User authentication state
  - Cart persistence
  - Admin privileges

### 3. Input Validation
- Form validation on both client and server
- CSRF protection (Flask built-in)
- SQL injection prevention (parameterized queries for SQLite)
- XSS prevention (Jinja2 auto-escaping)

### 4. Authorization
- Role-based access:
  - Customers: Order placement, tracking
  - Drivers: Delivery management
  - Admins: Full system access
- Route protection with `@app.route` decorators
- Session-based authentication checks

---

## 📊 Data Flow

### Order Placement Flow

```
1. Customer browses menu (GET /menu)
   ↓
2. Adds items to cart (POST /cart)
   ↓
3. Goes to checkout (GET /checkout)
   ↓
4. Selects delivery address
   ↓
5. Places order (POST /checkout)
   ↓
6. Order saved to orders.csv
   ↓
7. Redirect to confirmation page
```

### Delivery Flow

```
1. Driver accesses dashboard (GET /driver/delivery-dashboard)
   ↓
2. Views available orders
   ↓
3. Adds orders to route (JavaScript)
   ↓
4. Sets start location
   ↓
5. Optimizes route (POST /api/route-optimizer)
   ↓
6. Route optimization backend calculates optimal route
   ↓
7. Route displayed on map
   ↓
8. Driver starts GPS tracking
   ↓
9. Location updates sent to server (POST /api/driver/location)
   ↓
10. Customer sees driver location (GET /api/tracking/<id>)
   ↓
11. Driver marks delivered (POST /api/driver/mark-delivered/<id>)
   ↓
12. Order status updated to 'completed'
```

### Real-Time Tracking Flow

```
Customer Browser              Flask Server              Driver Browser
     │                            │                            │
     │  GET /api/tracking/123     │                            │
     ├───────────────────────────>│                            │
     │                            │  Check driver_locations.json
     │                            │                            │
     │  {location, status, eta}   │                            │
     │<───────────────────────────┤                            │
     │                            │                            │
     │                            │  POST /api/driver/location │
     │                            │<───────────────────────────┤
     │                            │  Update driver_locations.json
     │                            │                            │
     │  (Next poll in 5 seconds)  │                            │
```

---

## 🗄️ Database Schema

### Users CSV
```csv
user_id, email, password_hash, name, phone, address, created_at
```

### Orders CSV
```csv
order_id, user_id, items (JSON), allergies (JSON), subtotal, tax, 
delivery_fee, tip, total, status, delivery_address, created_at
```

### Menu CSV
```csv
item_id, name, description, price, category, image
```

### Employees SQLite
```sql
CREATE TABLE employees (
    id INTEGER PRIMARY KEY,
    employee_id TEXT UNIQUE,
    first_name TEXT,
    last_name TEXT,
    email TEXT UNIQUE,
    gender TEXT,
    dob TEXT,
    mobile TEXT,
    address TEXT,
    job_title TEXT,
    notes TEXT,
    status TEXT DEFAULT 'active',
    created_at TEXT
)
```

---

## 🔄 State Management

### Client-Side State
- **Session Storage:** Cart, wishlist, user info
- **JavaScript Variables:** 
  - Map instances
  - Route data
  - Current location
  - Tracking intervals

### Server-Side State
- **Flask Sessions:** User authentication, cart, admin status
- **File-Based:** 
  - Driver locations (JSON)
  - Admin profile (JSON)
  - All data (CSV/SQLite)

---

## 🚀 Performance Optimizations

### 1. Caching
- Static files served efficiently
- Browser caching for CSS/JS
- Session-based data caching

### 2. Lazy Loading
- Map tiles loaded on demand
- Route optimization only when needed
- Images loaded as needed

### 3. Efficient Algorithms
- O(n log n) sorting for route optimization
- Distance matrix pre-calculation
- Batch geocoding for multiple addresses

### 4. Database Optimization
- Indexed SQLite tables
- CSV reading optimized (only when needed)
- JSON file updates (append-only where possible)

---

## 🔧 Development Tools

### Dependencies
- **Python:** Flask, Werkzeug, ReportLab, requests
- **Node.js:** Express, CORS, dotenv
- **React:** React, React-Leaflet, Axios

### Build Tools
- **Python:** pip (package manager)
- **Node.js:** npm (package manager)
- **No build step required** for Flask app (runs directly)

### Development Features
- **Debug Mode:** Flask debug mode enabled
- **Hot Reload:** Automatic server restart on code changes
- **Error Handling:** Comprehensive try-catch blocks
- **Logging:** Console logging for debugging

---

## 🌐 External Integrations

### 1. Google Maps API
- **Services:**
  - Geocoding API
  - Directions API
  - Places API
  - Distance Matrix API
- **Authentication:** API key in environment variables
- **Fallback:** Works without API (uses estimates)

### 2. OpenWeather API
- **Purpose:** Weather data for routes
- **Usage:** Route optimization considers weather
- **Optional:** App works without it

### 3. OpenStreetMap
- **Purpose:** Map tiles (free alternative)
- **Usage:** Leaflet.js uses OSM tiles
- **No API key required**

---

## 📱 Responsive Design

### Breakpoints
- **Mobile:** < 768px
- **Tablet:** 768px - 1024px
- **Desktop:** > 1024px

### Mobile Optimizations
- Touch-friendly buttons
- Responsive grid layouts
- Mobile-first CSS
- Collapsible navigation
- Bottom sheets for mobile

---

## 🔔 Real-Time Features

### 1. Browser Notifications
- **API:** Web Notifications API
- **Permission:** Requested on first visit
- **Updates:** Polling every 10 seconds
- **Triggers:** Order status changes

### 2. Location Tracking
- **API:** Geolocation API
- **Frequency:** Every 5 seconds
- **Accuracy:** High accuracy mode
- **Updates:** Sent to server automatically

### 3. Status Polling
- **Method:** JavaScript setInterval
- **Frequency:** 5-10 seconds
- **Endpoints:** Order status, driver location
- **Efficiency:** Only for active orders

---

## 🧪 Testing & Quality

### Error Handling
- Try-catch blocks throughout
- Graceful degradation
- User-friendly error messages
- Fallback mechanisms

### Input Validation
- Client-side validation (HTML5, JavaScript)
- Server-side validation (Python)
- Type checking
- Range validation

### Code Organization
- Modular structure
- Separation of concerns
- Reusable functions
- Clear naming conventions

---

## 📈 Scalability Considerations

### Current Architecture
- **Suitable for:** Small to medium scale
- **Limitations:** File-based storage
- **Strengths:** Simple, easy to deploy

### Future Scalability Options
1. **Database Migration:** Move from CSV to PostgreSQL/MySQL
2. **Caching Layer:** Add Redis for session/data caching
3. **Load Balancing:** Multiple Flask instances
4. **CDN:** Static file delivery
5. **WebSockets:** Real-time updates (instead of polling)
6. **Microservices:** Separate services for different features

---

## 🔒 Security Best Practices

### Implemented
- Password hashing
- Session management
- Input validation
- XSS prevention (template escaping)
- CSRF protection (Flask)

### Recommendations for Production
- HTTPS/SSL certificates
- Environment variables for secrets
- Rate limiting
- SQL injection prevention (already done)
- Regular security updates
- API key rotation

---

## 📦 Deployment

### Development
- **Server:** Flask development server
- **Port:** 5001
- **Mode:** Debug mode (auto-reload)

### Production Considerations
- Use production WSGI server (Gunicorn, uWSGI)
- Reverse proxy (Nginx)
- Environment variables for config
- Database migration
- Static file serving optimization
- Error logging and monitoring

---

## 🎯 Key Technical Achievements

1. **Hybrid Architecture:** Python Flask + Node.js working together
2. **Real-Time Tracking:** GPS + WebSocket-like polling
3. **Route Optimization:** Multiple algorithm strategies
4. **Responsive Design:** Mobile-first approach
5. **Modular Code:** Separation of concerns
6. **API Integration:** Google Maps, Weather services
7. **State Management:** Session + file-based persistence
8. **Security:** Password hashing, session management

This project demonstrates full-stack development with multiple technologies integrated seamlessly!

