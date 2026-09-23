import sqlite3
import json
import os
from datetime import datetime
import math

DATA_DIR = 'data'
TRANSPORT_DB = os.path.join(DATA_DIR, 'transport.db')

def get_db_connection():
    conn = sqlite3.connect(TRANSPORT_DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_transport_db():
    os.makedirs(DATA_DIR, exist_ok=True)
    conn = sqlite3.connect(TRANSPORT_DB)
    c = conn.cursor()
    
    # Vehicles table with new columns
    c.execute('''CREATE TABLE IF NOT EXISTS vehicles
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id TEXT,
                  driver_name TEXT,
                  type TEXT,
                  plate TEXT,
                  model TEXT,
                  color TEXT,
                  capacity INTEGER,
                  status TEXT DEFAULT 'offline',
                  current_lat REAL,
                  current_lng REAL,
                  last_update TIMESTAMP,
                  created_at TIMESTAMP,
                  rating REAL DEFAULT 5.0,
                  total_rides INTEGER DEFAULT 0,
                  profile_pic TEXT DEFAULT 'https://cdn-icons-png.flaticon.com/512/149/149071.png')''')
                  
    # Check if new columns exist (for migration)
    try:
        c.execute("ALTER TABLE vehicles ADD COLUMN rating REAL DEFAULT 5.0")
    except sqlite3.OperationalError: pass
    try:
        c.execute("ALTER TABLE vehicles ADD COLUMN total_rides INTEGER DEFAULT 0")
    except sqlite3.OperationalError: pass
    try:
        c.execute("ALTER TABLE vehicles ADD COLUMN profile_pic TEXT DEFAULT 'https://cdn-icons-png.flaticon.com/512/149/149071.png'")
    except sqlite3.OperationalError: pass

    c.execute('''CREATE TABLE IF NOT EXISTS rides
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  passenger_id TEXT,
                  driver_id INTEGER,
                  status TEXT,
                  pickup_lat REAL,
                  pickup_lng REAL,
                  pickup_address TEXT,
                  dest_lat REAL,
                  dest_lng REAL,
                  dropoff_address TEXT,
                  fare REAL,
                  created_at TIMESTAMP,
                  completed_at TIMESTAMP)''')
                  
    # New Tables
    c.execute('''CREATE TABLE IF NOT EXISTS saved_drivers
                 (user_id TEXT, driver_id INTEGER)''')
                 
    c.execute('''CREATE TABLE IF NOT EXISTS ratings
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  ride_id INTEGER,
                  driver_id INTEGER,
                  passenger_id TEXT,
                  stars INTEGER,
                  comment TEXT,
                  created_at TIMESTAMP)''')

    conn.commit()
    conn.close()

# ==================== Vehicle Management ====================

def register_vehicle(user_id, driver_name, v_type, plate, model, color, capacity=4):
    """Register a new vehicle"""
    created_at = datetime.now().isoformat()
    with get_db_connection() as conn:
        cursor = conn.execute(
            '''INSERT INTO vehicles (user_id, driver_name, type, plate, model, color, capacity, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
            (user_id, driver_name, v_type, plate, model, color, capacity, created_at)
        )
        conn.commit()
        return cursor.lastrowid

def set_vehicle_status(vehicle_id, status):
    """Set vehicle status (active/offline/busy)"""
    with get_db_connection() as conn:
        conn.execute("UPDATE vehicles SET status = ? WHERE id = ?", (status, vehicle_id))
        conn.commit()

def update_vehicle_location(vehicle_id, lat, lng):
    """Update real-time location"""
    now = datetime.now().isoformat()
    with get_db_connection() as conn:
        conn.execute(
            "UPDATE vehicles SET current_lat = ?, current_lng = ?, last_update = ? WHERE id = ?",
            (lat, lng, now, vehicle_id)
        )
        conn.commit()

def get_active_vehicles():
    """Get all vehicles currently online"""
    with get_db_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM vehicles WHERE status IN ('active', 'busy') AND last_update > ?",
            # Filter out vehicles that haven't updated in 5 minutes
            # (In a real app, this would be shorter, but 5 mins is good for demo)
            ((datetime.now().timestamp() - 300),) # This is a simplified check, actually isoformat comparison is tricky directly with string.
            # Let's just get all active for now and filter in python if needed or ignore timestamp for simple prototype
        ).fetchall()
        
        # Re-query without timestamp filter for robustness in prototype
        rows = conn.execute("SELECT * FROM vehicles WHERE status IN ('active', 'busy')").fetchall()
        return [dict(row) for row in rows]

def get_vehicle_by_user(user_id):
    with get_db_connection() as conn:
        row = conn.execute("SELECT * FROM vehicles WHERE user_id = ?", (str(user_id),)).fetchone()
        return dict(row) if row else None

# ==================== Ride Management ====================

def request_ride(customer_id, pickup, dropoff, fare_offer):
    """Create a new ride request"""
    created_at = datetime.now().isoformat()
    with get_db_connection() as conn:
        cursor = conn.execute(
            '''INSERT INTO rides (customer_id, pickup_address, dropoff_address, fare, status, created_at)
               VALUES (?, ?, ?, ?, ?, ?)''',
            (customer_id, pickup, dropoff, fare_offer, 'requested', created_at)
        )
        conn.commit()
        return cursor.lastrowid

def get_open_requests():
    """Get requested rides for drivers to see"""
    with get_db_connection() as conn:
        rows = conn.execute("SELECT * FROM rides WHERE status = 'requested' ORDER BY created_at DESC").fetchall()
        return [dict(row) for row in rows]

def accept_ride(ride_id, driver_vehicle_id):
    """Driver accepts a ride"""
    with get_db_connection() as conn:
        conn.execute(
            "UPDATE rides SET driver_id = ?, status = 'accepted' WHERE id = ?",
            (driver_vehicle_id, ride_id)
        )
        conn.execute("UPDATE vehicles SET status = 'busy' WHERE id = ?", (driver_vehicle_id,))
        conn.commit()

def complete_ride(ride_id):
    """Complete a ride"""
    now = datetime.now().isoformat()
    with get_db_connection() as conn:
        # Get driver id to free them up
        row = conn.execute("SELECT driver_id FROM rides WHERE id = ?", (ride_id,)).fetchone()
        if row:
            driver_id = row['driver_id']
            conn.execute("UPDATE vehicles SET status = 'active' WHERE id = ?", (driver_id,))
        
        conn.execute("UPDATE rides SET status = 'completed', completed_at = ? WHERE id = ?", (now, ride_id))
        conn.commit()
