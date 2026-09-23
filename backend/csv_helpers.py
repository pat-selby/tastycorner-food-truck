"""
CSV Helper Functions
Manage drivers, vehicles, and enhanced orders
"""

import csv
import os
from datetime import datetime
from werkzeug.security import generate_password_hash


# File paths
DRIVERS_CSV = 'data/drivers.csv'
VEHICLES_CSV = 'data/vehicles.csv'


def init_drivers_csv():
    """Initialize drivers CSV file"""
    os.makedirs('data', exist_ok=True)
    if not os.path.exists(DRIVERS_CSV):
        with open(DRIVERS_CSV, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                'driver_id', 'name', 'email', 'password_hash', 'phone',
                'vehicle_id', 'status', 'current_lat', 'current_lng',
                'last_location_update', 'created_at'
            ])


def init_vehicles_csv():
    """Initialize vehicles CSV file"""
    os.makedirs('data', exist_ok=True)
    if not os.path.exists(VEHICLES_CSV):
        with open(VEHICLES_CSV, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                'vehicle_id', 'license_plate', 'make', 'model',
                'capacity_kg', 'capacity_items', 'created_at'
            ])


def get_drivers():
    """Get all drivers from CSV"""
    init_drivers_csv()
    drivers = []
    with open(DRIVERS_CSV, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            drivers.append(row)
    return drivers


def get_driver_by_id(driver_id):
    """Get driver by ID"""
    drivers = get_drivers()
    for driver in drivers:
        if driver['driver_id'] == driver_id:
            return driver
    return None


def get_driver_by_email(email):
    """Get driver by email"""
    drivers = get_drivers()
    for driver in drivers:
        if driver['email'] == email:
            return driver
    return None


def create_driver(name, email, password, phone, vehicle_id=None):
    """Create a new driver"""
    init_drivers_csv()
    
    # Check if email already exists
    if get_driver_by_email(email):
        raise ValueError("Email already exists")
    
    # Generate driver ID
    drivers = get_drivers()
    if drivers:
        last_id = max([int(d['driver_id'].replace('DRV', '')) for d in drivers if d['driver_id'].startswith('DRV')])
        driver_id = f"DRV{last_id + 1:03d}"
    else:
        driver_id = "DRV001"
    
    password_hash = generate_password_hash(password)
    created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    with open(DRIVERS_CSV, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            driver_id, name, email, password_hash, phone,
            vehicle_id or '', 'offline', '', '',
            '', created_at
        ])
    
    return driver_id


def update_driver_location(driver_id, lat, lng):
    """Update driver's current location"""
    drivers = get_drivers()
    updated = False
    
    for driver in drivers:
        if driver['driver_id'] == driver_id:
            driver['current_lat'] = str(lat)
            driver['current_lng'] = str(lng)
            driver['last_location_update'] = datetime.now().isoformat()
            updated = True
            break
    
    if updated:
        save_drivers(drivers)
    
    return updated


def update_driver_status(driver_id, status):
    """Update driver status (offline, available, busy)"""
    drivers = get_drivers()
    updated = False
    
    for driver in drivers:
        if driver['driver_id'] == driver_id:
            driver['status'] = status
            updated = True
            break
    
    if updated:
        save_drivers(drivers)
    
    return updated


def save_drivers(drivers):
    """Save all drivers to CSV"""
    with open(DRIVERS_CSV, 'w', newline='', encoding='utf-8') as f:
        if not drivers:
            return
        
        fieldnames = drivers[0].keys()
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(drivers)


def get_vehicles():
    """Get all vehicles from CSV"""
    init_vehicles_csv()
    vehicles = []
    with open(VEHICLES_CSV, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            vehicles.append(row)
    return vehicles


def get_vehicle_by_id(vehicle_id):
    """Get vehicle by ID"""
    vehicles = get_vehicles()
    for vehicle in vehicles:
        if vehicle['vehicle_id'] == vehicle_id:
            return vehicle
    return None


def create_vehicle(license_plate, make, model, capacity_kg=50, capacity_items=10):
    """Create a new vehicle"""
    init_vehicles_csv()
    
    # Generate vehicle ID
    vehicles = get_vehicles()
    if vehicles:
        last_id = max([int(v['vehicle_id'].replace('VEH', '')) for v in vehicles if v['vehicle_id'].startswith('VEH')])
        vehicle_id = f"VEH{last_id + 1:03d}"
    else:
        vehicle_id = "VEH001"
    
    created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    with open(VEHICLES_CSV, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            vehicle_id, license_plate, make, model,
            capacity_kg, capacity_items, created_at
        ])
    
    return vehicle_id


def save_vehicles(vehicles):
    """Save all vehicles to CSV"""
    with open(VEHICLES_CSV, 'w', newline='', encoding='utf-8') as f:
        if not vehicles:
            return
        
        fieldnames = vehicles[0].keys()
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(vehicles)


def get_available_drivers():
    """Get all drivers with status 'available'"""
    drivers = get_drivers()
    return [d for d in drivers if d['status'] == 'available']


def assign_driver_to_vehicle(driver_id, vehicle_id):
    """Assign a driver to a vehicle"""
    drivers = get_drivers()
    updated = False
    
    for driver in drivers:
        if driver['driver_id'] == driver_id:
            driver['vehicle_id'] = vehicle_id
            updated = True
            break
    
    if updated:
        save_drivers(drivers)
    
    return updated
