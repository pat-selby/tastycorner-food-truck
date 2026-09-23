from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for
from shuttle_system import (
    register_vehicle, set_vehicle_status, update_vehicle_location, 
    get_active_vehicles, request_ride, get_open_requests, accept_ride, 
    complete_ride, get_vehicle_by_user, init_transport_db
)

transport_bp = Blueprint('transport', __name__)

# Initialize DB on import (or you can call this from app.py)
init_transport_db()

@transport_bp.route('/app/landing')
def landing():
    """New Entry Point"""
    return render_template('mobile/landing.html')

@transport_bp.route('/app/login/passenger', methods=['GET', 'POST'])
def login_passenger():
    return handle_login('passenger')

@transport_bp.route('/app/login/driver', methods=['GET', 'POST'])
def login_driver():
    return handle_login('driver')

def handle_login(role):
    if request.method == 'POST':
        email = request.form.get('email')
        if email.endswith('@gram.edu') or email.endswith('.edu'):
            session['user_id'] = email.split('@')[0]
            session['user_name'] = email.split('@')[0].title()
            session['role'] = role
            
            if role == 'driver':
                # Check if registered, else go to registration
                return redirect(url_for('transport.driver_dashboard'))
            else:
                return redirect(url_for('transport.welcome'))
        else:
            return render_template('mobile/login.html', role=role, error="Invalid School Email")
            
    return render_template('mobile/login.html', role=role)

@transport_bp.route('/app/welcome')
def welcome():
    """Welcome Splash Screen"""
    if 'user_id' not in session:
        return redirect(url_for('transport.landing'))
    return render_template('mobile/welcome.html')

@transport_bp.route('/app/transport')
def transport_home():
    """Main Passenger View (Map)"""
    if 'user_id' not in session:
        return redirect(url_for('transport.login_passenger'))
    return render_template('mobile/map_view.html')

@transport_bp.route('/app/drive')
def driver_dashboard():
    """Driver View"""
    if 'user_id' not in session:
        return redirect(url_for('transport.login_driver'))
        
    # In a real app, check if user is a registered driver
    # For prototype, we'll just show the registration or dashboard
    user_id = session.get('user_id')
    vehicle = get_vehicle_by_user(user_id)
    
    if not vehicle:
        return redirect(url_for('transport.register_driver_view'))
        
    return render_template('mobile/driver_mode.html', vehicle=vehicle)

@transport_bp.route('/app/drive/register', methods=['GET', 'POST'])
def register_driver_view():
    """Driver Registration"""
    if request.method == 'POST':
        user_id = session.get('user_id', 'demo_user') # Demo fallback
        name = request.form.get('name')
        v_type = request.form.get('type')
        plate = request.form.get('plate')
        model = request.form.get('model')
        color = request.form.get('color', 'White')
        
        register_vehicle(user_id, name, v_type, plate, model, color)
        return redirect(url_for('transport.driver_dashboard'))
        
    return render_template('mobile/driver_registration.html')

# ==================== API Endpoints ====================

@transport_bp.route('/api/transport/vehicles')
def api_get_vehicles():
    """Get all active vehicles for the map"""
    vehicles = get_active_vehicles()
    return jsonify(vehicles)

@transport_bp.route('/api/transport/update_location', methods=['POST'])
def api_update_location():
    """Driver updates their location"""
    data = request.json
    vehicle_id = data.get('vehicle_id')
    lat = data.get('lat')
    lng = data.get('lng')
    
    update_vehicle_location(vehicle_id, lat, lng)
    return jsonify({'status': 'ok'})

@transport_bp.route('/api/transport/request_ride', methods=['POST'])
def api_request_ride():
    """Passenger requests a ride"""
    data = request.json
    customer_id = session.get('user_id', 'guest')
    pickup = data.get('pickup')
    dropoff = data.get('dropoff')
    fare = data.get('fare')
    
    ride_id = request_ride(customer_id, pickup, dropoff, fare)
    return jsonify({'status': 'ok', 'ride_id': ride_id})

@transport_bp.route('/api/transport/nearby_requests')
def api_nearby_requests():
    """Driver sees requests"""
    requests = get_open_requests()
    return jsonify(requests)

@transport_bp.route('/admin/transport')
def admin_dashboard():
    """Admin Transport Dashboard"""
    # In real app, check admin session
    return render_template('admin/transport_dashboard.html')

# ==================== Microsoft Authentication ====================

@transport_bp.route('/auth/microsoft/verify', methods=['POST'])
def microsoft_verify():
    """Verify Microsoft OAuth token and create session"""
    try:
        data = request.json
        access_token = data.get('accessToken')
        account = data.get('account', {})
        
        # Validate email domain
        email = account.get('username', '')
        if not email.endswith('@gram.edu'):
            return jsonify({'error': 'Invalid email domain'}), 403
        
        # In production, verify the token with Microsoft Graph API
        # For now, trust the client-side validation
        
        # Create session
        user_id = email.split('@')[0]
        session['user_id'] = user_id
        session['user_name'] = account.get('name', user_id.title())
        session['email'] = email
        session['auth_method'] = 'microsoft'
        
        # Determine role from session storage (set on landing page)
        # In production, check database for driver registration
        role = request.json.get('role', 'passenger')
        session['role'] = role
        
        return jsonify({
            'success': True,
            'role': role,
            'user': {
                'id': user_id,
                'name': session['user_name'],
                'email': email
            }
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@transport_bp.route('/auth/logout', methods=['POST'])
def auth_logout():
    """Clear session"""
    session.clear()
    return jsonify({'success': True})
