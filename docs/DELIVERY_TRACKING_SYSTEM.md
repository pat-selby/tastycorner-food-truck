# Delivery Tracking System - Complete Guide

## Overview

The TastyCorner app now includes a comprehensive delivery tracking system similar to DoorDash, with features for both delivery drivers and customers. The system integrates the route optimization features into a real-time delivery management platform.

## Features

### For Delivery Drivers 🚚

1. **Delivery Dashboard**
   - Access via "Driver" link in navigation (when logged in)
   - View all pending and out-for-delivery orders
   - Add orders to delivery route
   - Optimize delivery routes automatically
   - Real-time location tracking
   - Navigation instructions
   - Mark deliveries as completed

2. **Route Optimization**
   - Automatic route optimization using the route optimization backend
   - Visual map display with markers and route lines
   - Route statistics (distance, time, stops)
   - Priority-based delivery ordering
   - Urgent delivery handling

3. **Real-Time Tracking**
   - GPS location tracking
   - Automatic location updates sent to server
   - Live navigation instructions
   - Next stop banner
   - Distance to next stop

4. **Delivery Management**
   - Add multiple orders to route
   - Mark deliveries as completed
   - Update route dynamically
   - View delivery statistics

### For Customers 📍

1. **Order Tracking Page**
   - Access from order confirmation or orders page
   - Real-time driver location on map
   - Estimated arrival time (ETA)
   - Distance to delivery
   - Order status timeline
   - Driver information

2. **Live Updates**
   - Automatic location updates every 5 seconds
   - Visual driver marker on map
   - Route visualization
   - Status updates

3. **Order Status Timeline**
   - Order Placed
   - Preparing
   - Out for Delivery
   - Delivered

## How It Works

### Driver Workflow

1. **Access Dashboard**
   - Log in to TastyCorner
   - Click "Driver" in navigation
   - View available orders

2. **Set Start Location**
   - Enter address manually, or
   - Click "Use Current" to use GPS location

3. **Add Orders to Route**
   - Click "Add to Route" on orders
   - Orders are automatically geocoded
   - Added to delivery stops list

4. **Optimize Route**
   - Click "Optimize Route" button
   - System calculates optimal delivery order
   - Route displayed on map

5. **Start Delivery**
   - Click "Start Tracking" to begin GPS tracking
   - Location updates sent to server automatically
   - Navigation instructions appear
   - Next stop banner shows current destination

6. **Complete Deliveries**
   - Click "Mark Delivered" when at customer location
   - Order status updated to "completed"
   - Stop removed from route
   - Next stop automatically updated

### Customer Workflow

1. **Place Order**
   - Order placed through normal checkout
   - Order status: "pending"

2. **Track Order**
   - Click "Track Order" on order confirmation page
   - Or click "Track" button on orders page
   - Tracking page opens with map

3. **View Updates**
   - See driver location in real-time
   - View estimated arrival time
   - Check order status timeline
   - See distance to delivery

4. **Receive Delivery**
   - Status updates to "completed" when driver marks delivered
   - Timeline shows delivery completion

## Technical Architecture

### Backend (Flask)

**Routes:**
- `/driver/delivery-dashboard` - Driver dashboard page
- `/track-order/<order_id>` - Customer tracking page
- `/api/driver/location` - Update driver location (POST)
- `/api/tracking/<order_id>` - Get tracking info (GET)
- `/api/driver/mark-delivered/<order_id>` - Mark order delivered (POST)

**Data Storage:**
- `data/driver_locations.json` - Stores driver locations for each order
- Format: `{ "order_id": { "lat": float, "lng": float, "driver_name": str, "timestamp": str } }`

**Integration:**
- Uses route optimization backend API (port 5000)
- Geocoding for address conversion
- Route calculation for ETA

### Frontend

**Driver Dashboard:**
- `templates/driver/delivery_dashboard.html` - Main dashboard template
- `static/js/delivery_dashboard.js` - JavaScript functionality
- Leaflet.js for map display
- Real-time GPS tracking using Web Geolocation API

**Customer Tracking:**
- `templates/order_tracking.html` - Tracking page template
- Embedded JavaScript for live updates
- Polling every 5 seconds for location updates
- Leaflet.js for map display

### Real-Time Updates

**Driver Side:**
- Uses `navigator.geolocation.watchPosition()` for continuous tracking
- Updates sent to server every location change
- High accuracy GPS enabled

**Customer Side:**
- Polls `/api/tracking/<order_id>` every 5 seconds
- Updates map marker position
- Updates ETA and distance
- Updates status timeline

## Setup Instructions

### 1. Start Route Optimization Backend

```bash
cd "Route Optimization/server"
node index.js
```

Server should run on port 5000.

### 2. Start Flask App

```bash
python app.py
```

### 3. Access Features

**For Drivers:**
1. Log in to TastyCorner
2. Click "Driver" in navigation
3. Start managing deliveries

**For Customers:**
1. Place an order
2. Click "Track Order" on confirmation page
3. View real-time tracking

## API Endpoints

### Driver Location Update
```
POST /api/driver/location
Body: {
    "order_id": int,
    "lat": float,
    "lng": float
}
```

### Get Tracking Info
```
GET /api/tracking/<order_id>
Response: {
    "status": str,
    "driver_location": { "lat": float, "lng": float },
    "driver_name": str,
    "eta": str,
    "distance": str,
    "route": [[lat, lng], ...]
}
```

### Mark Order Delivered
```
POST /api/driver/mark-delivered/<order_id>
Response: {
    "success": bool,
    "message": str
}
```

## Features from Route Optimization

All features from the route optimization system are integrated:

✅ **Route Optimization**
- Nearest neighbor algorithm
- Priority-based ordering
- Time window support
- Urgent delivery handling

✅ **Real-Time Tracking**
- GPS location updates
- Auto-reoptimization (if driver goes off-route)
- Distance calculations
- Time estimates

✅ **Navigation Features**
- Turn-by-turn directions
- Next stop banner
- Route visualization
- Parking location detection

✅ **Weather & Traffic** (when backend configured)
- Weather alerts
- Traffic conditions
- Route adjustments

## Future Enhancements

Potential improvements:
- WebSocket for real-time updates (instead of polling)
- Push notifications for customers
- Driver chat/call customer
- Multiple drivers support
- Delivery history and analytics
- Route sharing with customers
- Photo confirmation on delivery
- Customer rating system

## Security Notes

- Driver location updates require authentication
- Customers can only track their own orders
- Order verification before location access
- Session-based authentication

## Troubleshooting

### Driver location not updating
- Check browser permissions for location access
- Verify route optimization server is running
- Check browser console for errors

### Customer can't see driver
- Verify order status is "out_for_delivery"
- Check driver has started tracking
- Verify driver location updates are being sent

### Route optimization not working
- Ensure route optimization server is running on port 5000
- Check Google Maps API key is configured (optional)
- Verify start location and stops are set

## Integration with Existing Features

- **Orders System**: Integrates with existing order management
- **User System**: Uses existing user authentication
- **Admin Dashboard**: Admins can still manage orders
- **Route Optimizer**: Uses the same backend route optimization

The delivery tracking system seamlessly integrates with all existing TastyCorner features while adding powerful new capabilities for both drivers and customers.

