"""
Enhanced App Features
Add this to your main app.py to enable:
- JWT authentication for driver app
- Google Maps geocoding
- Stripe payment integration
- WebSocket real-time tracking
- Route optimization endpoints
"""

import jwt
import stripe
import os
import random
from datetime import datetime, timedelta
from flask import jsonify, request
from flask_socketio import SocketIO, emit, join_room
from werkzeug.security import check_password_hash
from geopy.geocoders import GoogleV3

# Import backend modules
import sys
sys.path.append('backend')
from google_routes import compute_route_matrix, compute_route, USE_MOCK_DATA
from ortools_solver import solve_vrp, solve_vrp_with_time_matrix
from csv_helpers import (
    get_driver_by_email, update_driver_location, update_driver_status,
    get_available_drivers, init_drivers_csv, init_vehicles_csv
)

# Environment variables
GOOGLE_MAPS_API_KEY = os.environ.get('GOOGLE_MAPS_API_KEY', '')
STRIPE_SECRET_KEY = os.environ.get('STRIPE_SECRET_KEY', '')
STRIPE_PUBLISHABLE_KEY = os.environ.get('STRIPE_PUBLISHABLE_KEY', '')
STRIPE_WEBHOOK_SECRET = os.environ.get('STRIPE_WEBHOOK_SECRET', '')
JWT_SECRET = os.environ.get('JWT_SECRET', 'your-secret-key-change-in-production')
JWT_EXPIRATION = 86400  # 24 hours

# Initialize Stripe
stripe.api_key = STRIPE_SECRET_KEY

# Track connected WebSocket clients
connected_clients = {}  # {order_id: [sid1, sid2, ...]}


def init_enhanced_features(app):
    """
    Initialize all enhanced features
    Call this from your main app.py after creating the Flask app
    
    Usage in app.py:
        from enhanced_features import init_enhanced_features, socketio
        
        app = Flask(__name__)
        socketio = init_enhanced_features(app)
        
        if __name__ == '__main__':
            socketio.run(app, host='0.0.0.0', port=5001, debug=True)
    """
    # Initialize CSV files
    init_drivers_csv()
    init_vehicles_csv()
    
    # Initialize SocketIO
    socketio = SocketIO(app, cors_allowed_origins="*")
    
    # Register WebSocket handlers
    register_socketio_handlers(socketio, app)
    
    # Register API routes
    register_api_routes(app)
    
    return socketio


def register_api_routes(app):
    """Register all new API routes"""
    
    # ==================== JWT Authentication ====================
    
    @app.route('/api/auth/driver-login', methods=['POST'])
    def driver_login():
        """Driver login - returns JWT for mobile app"""
        data = request.json
        email = data.get('email')
        password = data.get('password')
        
        driver = get_driver_by_email(email)
        if driver and check_password_hash(driver['password_hash'], password):
            token = generate_jwt_token(driver['driver_id'], 'driver')
            return jsonify({
                'success': True,
                'token': token,
                'driver': {
                    'driver_id': driver['driver_id'],
                    'name': driver['name'],
                    'email': driver['email'],
                    'vehicle_id': driver['vehicle_id'],
                    'status': driver['status']
                }
            })
        return jsonify({'success': False, 'error': 'Invalid credentials'}), 401
    
    
    # ==================== Geocoding ====================
    
    @app.route('/api/geocode', methods=['POST'])
    def geocode_address_api():
        """Geocode an address to lat/lng"""
        data = request.json
        address = data.get('address')
        
        if not address:
            return jsonify({'error': 'Address required'}), 400
        
        try:
            lat, lng = geocode_address(address)
            if lat and lng:
                return jsonify({'success': True, 'lat': lat, 'lng': lng})
            return jsonify({'error': 'Geocoding failed'}), 400
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    
    @app.route('/api/orders/<order_id>/geocode', methods=['POST'])
    def geocode_order(order_id):
        """Geocode order delivery address"""
        from app import get_all_orders, save_orders  # Import from main app
        
        orders = get_all_orders()
        order = next((o for o in orders if o['order_id'] == order_id), None)
        
        if not order:
            return jsonify({'error': 'Order not found'}), 404
        
        try:
            lat, lng = geocode_address(order['delivery_address'])
            
            if lat and lng:
                # Update order with coordinates
                order['delivery_lat'] = lat
                order['delivery_lng'] = lng
                save_orders(orders)
                return jsonify({'success': True, 'lat': lat, 'lng': lng})
            
            return jsonify({'error': 'Geocoding failed'}), 400
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    
    # ==================== Stripe Payments ====================
    
    @app.route('/api/payments/create-intent', methods=['POST'])
    def create_payment_intent():
        """Create Stripe PaymentIntent"""
        from app import get_all_orders, save_orders
        
        data = request.json
        order_id = data.get('order_id')
        
        orders = get_all_orders()
        order = next((o for o in orders if o['order_id'] == order_id), None)
        
        if not order:
            return jsonify({'error': 'Order not found'}), 404
        
        try:
            # Convert to cents
            amount_cents = int(float(order['total']) * 100)
            
            intent = stripe.PaymentIntent.create(
                amount=amount_cents,
                currency='usd',
                metadata={'order_id': order_id},
                automatic_payment_methods={'enabled': True}
            )
            
            # Save payment_intent_id to order
            order['payment_intent_id'] = intent.id
            order['payment_status'] = 'pending'
            save_orders(orders)
            
            return jsonify({
                'success': True,
                'client_secret': intent.client_secret,
                'payment_intent_id': intent.id,
                'publishable_key': STRIPE_PUBLISHABLE_KEY
            })
        except stripe.error.StripeError as e:
            return jsonify({'error': str(e)}), 400
    
    
    @app.route('/api/webhooks/stripe', methods=['POST'])
    def stripe_webhook():
        """Handle Stripe webhook events"""
        from app import get_all_orders, save_orders
        
        payload = request.data
        sig_header = request.headers.get('Stripe-Signature')
        
        try:
            event = stripe.Webhook.construct_event(
                payload, sig_header, STRIPE_WEBHOOK_SECRET
            )
        except ValueError:
            return jsonify({'error': 'Invalid payload'}), 400
        except stripe.error.SignatureVerificationError:
            return jsonify({'error': 'Invalid signature'}), 400
        
        # Handle payment success
        if event['type'] == 'payment_intent.succeeded':
            payment_intent = event['data']['object']
            order_id = payment_intent['metadata']['order_id']
            
            # Mark order as paid
            orders = get_all_orders()
            order = next((o for o in orders if o['order_id'] == order_id), None)
            if order:
                order['payment_status'] = 'paid'
                order['status'] = 'preparing'  # Move to next stage
                save_orders(orders)
                
                print(f"✓ Order {order_id} marked as PAID")
        
        elif event['type'] == 'payment_intent.payment_failed':
            payment_intent = event['data']['object']
            order_id = payment_intent['metadata']['order_id']
            
            orders = get_all_orders()
            order = next((o for o in orders if o['order_id'] == order_id), None)
            if order:
                order['payment_status'] = 'failed'
                save_orders(orders)
                
                print(f"✗ Order {order_id} payment FAILED")
        
        return jsonify({'status': 'success'}), 200
    
    
    # ==================== Route Optimization ====================
    
    @app.route('/api/routing/optimize', methods=['POST'])
    def optimize_route():
        """
        Optimize delivery route for multiple orders
        
        Request body:
        {
            "restaurant_location": {"latitude": 30.123, "longitude": -90.456},
            "orders": [
                {"order_id": "1", "latitude": 30.234, "longitude": -90.567},
                {"order_id": "2", "latitude": 30.345, "longitude": -90.678}
            ],
            "num_drivers": 1
        }
        """
        data = request.json
        restaurant = data['restaurant_location']
        orders = data['orders']
        num_drivers = data.get('num_drivers', 1)
        
        # Build locations list (depot first, then deliveries)
        locations = [restaurant] + [
            {"latitude": o['latitude'], "longitude": o['longitude']}
            for o in orders
        ]
        
        # Get distance/time matrix from Google Routes API
        try:
            matrix = compute_route_matrix(
                origins=locations,
                destinations=locations,
                api_key=GOOGLE_MAPS_API_KEY
            )
        except Exception as e:
            return jsonify({'error': f'Google Routes API error: {str(e)}'}), 500
        
        # Solve VRP with OR-Tools
        solution = solve_vrp_with_time_matrix(
            distance_matrix=matrix['distances'],
            time_matrix=matrix['durations'],
            num_vehicles=num_drivers,
            depot_index=0,
            max_time=7200  # 2 hours max
        )
        
        if not solution:
            return jsonify({'error': 'No solution found'}), 400
        
        # Map indices back to order IDs
        for route in solution['routes']:
            route['order_sequence'] = [
                orders[stop - 1]['order_id'] if stop > 0 else 'RESTAURANT'
                for stop in route['stops']
            ]
            route['order_details'] = [
                orders[stop - 1] if stop > 0 else restaurant
                for stop in route['stops']
            ]
        
        return jsonify({
            'success': True,
            'solution': solution,
            'matrix': matrix
        })
    
    
    @app.route('/api/routing/compute-route', methods=['POST'])
    def compute_optimized_route():
        """
        Compute route with waypoint optimization
        Returns polyline for map display
        """
        data = request.json
        origin = data['origin']
        destination = data['destination']
        waypoints = data.get('waypoints', [])
        
        try:
            route = compute_route(
                origin=origin,
                destination=destination,
                waypoints=waypoints,
                api_key=GOOGLE_MAPS_API_KEY
            )
            return jsonify({'success': True, 'route': route})
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    
    # ==================== Driver Management ====================
    
    @app.route('/api/drivers/available', methods=['GET'])
    def get_available_drivers_api():
        """Get all available drivers"""
        drivers = get_available_drivers()
        return jsonify({'drivers': drivers})
    
    
    @app.route('/api/drivers/<driver_id>/status', methods=['PUT'])
    def update_driver_status_api(driver_id):
        """Update driver status"""
        data = request.json
        status = data.get('status')
        
        if status not in ['offline', 'available', 'busy']:
            return jsonify({'error': 'Invalid status'}), 400
        
        success = update_driver_status(driver_id, status)
        if success:
            return jsonify({'success': True})
        return jsonify({'error': 'Driver not found'}), 404


def register_socketio_handlers(socketio, app):
    """Register WebSocket event handlers"""
    
    @socketio.on('connect')
    def handle_connect():
        print(f'✓ Client connected: {request.sid}')
    
    
    @socketio.on('disconnect')
    def handle_disconnect():
        print(f'✗ Client disconnected: {request.sid}')
        # Remove from all rooms
        for order_id, sids in connected_clients.items():
            if request.sid in sids:
                sids.remove(request.sid)
    
    
    @socketio.on('subscribe_order')
    def handle_subscribe_order(data):
        """Customer subscribes to order updates"""
        from app import get_all_orders
        
        order_id = str(data['order_id'])
        join_room(order_id)
        
        if order_id not in connected_clients:
            connected_clients[order_id] = []
        connected_clients[order_id].append(request.sid)
        
        print(f'✓ Client {request.sid} subscribed to order {order_id}')
        
        # Send current order status
        orders = get_all_orders()
        order = next((o for o in orders if o['order_id'] == order_id), None)
        if order:
            emit('order_update', {
                'order_id': order_id,
                'status': order['status'],
                'payment_status': order.get('payment_status', 'unpaid')
            })
    
    
    @socketio.on('driver_location_update')
    def handle_driver_location(data):
        """Driver sends GPS location update"""
        from app import save_driver_location
        
        order_id = str(data['order_id'])
        lat = data['lat']
        lng = data['lng']
        driver_id = data.get('driver_id')
        
        # Update driver location in CSV
        if driver_id:
            update_driver_location(driver_id, lat, lng)
        
        # Also save to driver_locations.json for backward compatibility
        save_driver_location(order_id, lat, lng, driver_id)
        
        # Broadcast to customers tracking this order
        emit('driver_location', {
            'lat': lat,
            'lng': lng,
            'timestamp': datetime.now().isoformat()
        }, room=order_id)
        
        print(f'→ Driver location update for order {order_id}: ({lat}, {lng})')


# ==================== Helper Functions ====================

def generate_jwt_token(user_id, role='driver'):
    """Generate JWT token for mobile app"""
    payload = {
        'user_id': user_id,
        'role': role,
        'exp': datetime.utcnow() + timedelta(seconds=JWT_EXPIRATION),
        'iat': datetime.utcnow()
    }
    return jwt.encode(payload, JWT_SECRET, algorithm='HS256')


def verify_jwt_token(token):
    """Verify JWT token"""
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None


def geocode_address(address):
    """Convert address to lat/lng using Google Geocoding API"""
    if USE_MOCK_DATA:
        print(f"⚠ MOCK DATA MODE: Geocoding '{address}'")
        # Return a random location near New Orleans (approx 30.0, -90.0)
        # Deterministic based on address string length to be consistent
        seed = sum(ord(c) for c in address)
        random.seed(seed)
        lat = 29.9511 + (random.random() - 0.5) * 0.1
        lng = -90.0715 + (random.random() - 0.5) * 0.1
        return lat, lng

    if not GOOGLE_MAPS_API_KEY:
        raise Exception("Google Maps API key not configured")
    
    geolocator = GoogleV3(api_key=GOOGLE_MAPS_API_KEY)
    location = geolocator.geocode(address)
    
    if location:
        return location.latitude, location.longitude
    return None, None


# Export socketio for use in main app
socketio = None
