import os
import sqlite3
import time
from shuttle_system import *

# Initialize DB
print("Initializing Database...")
init_transport_db()

# 1. Register Vehicles
print("\n--- Testing Registration ---")
shuttle_id = register_vehicle("user_1", "Shuttle Driver 1", "shuttle", "BUS-001", "Ford Transit", "White")
student_id = register_vehicle("user_2", "Student Dave", "student", "CAR-123", "Honda Civic", "Blue")
print(f"Registered Shuttle ID: {shuttle_id}")
print(f"Registered Student ID: {student_id}")

# 2. Go Online & Update Location
print("\n--- Testing Location Updates ---")
set_vehicle_status(shuttle_id, 'active')
set_vehicle_status(student_id, 'active')

update_vehicle_location(shuttle_id, 30.51, -90.51)
update_vehicle_location(student_id, 30.52, -90.52)
print("Locations updated.")

# 3. Check Active Vehicles
print("\n--- Testing Active Vehicles ---")
active = get_active_vehicles()
print(f"Found {len(active)} active vehicles.")
for v in active:
    print(f"- {v['driver_name']} ({v['type']}) at {v['current_lat']}, {v['current_lng']}")

if len(active) >= 2:
    print("PASS: Both vehicles found.")
else:
    print("FAIL: Vehicles missing.")

# 4. Request Ride
print("\n--- Testing Ride Request ---")
ride_id = request_ride("user_3", "Library", "Dorm A", 5.50)
print(f"Ride requested. ID: {ride_id}")

requests = get_open_requests()
print(f"Open requests: {len(requests)}")
if len(requests) > 0:
    print("PASS: Request found.")
else:
    print("FAIL: Request not found.")

print("\nVerification Complete.")
