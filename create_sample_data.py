"""
Create Sample Data for Testing
Run this script to create sample drivers and vehicles
"""

import sys
sys.path.append('backend')

from csv_helpers import (
    create_driver, create_vehicle, assign_driver_to_vehicle,
    get_drivers, get_vehicles
)

def create_sample_data():
    """Create sample drivers and vehicles for testing"""
    
    print("Creating sample data...")
    print("=" * 50)
    
    # Create drivers
    drivers_data = [
        {
            "name": "John Smith",
            "email": "john@example.com",
            "password": "password123",
            "phone": "555-0101"
        },
        {
            "name": "Sarah Johnson",
            "email": "sarah@example.com",
            "password": "password123",
            "phone": "555-0102"
        },
        {
            "name": "Mike Davis",
            "email": "mike@example.com",
            "password": "password123",
            "phone": "555-0103"
        }
    ]
    
    # Create vehicles
    vehicles_data = [
        {
            "license_plate": "ABC-123",
            "make": "Toyota",
            "model": "Camry",
            "capacity_kg": 50,
            "capacity_items": 10
        },
        {
            "license_plate": "XYZ-789",
            "make": "Honda",
            "model": "Civic",
            "capacity_kg": 40,
            "capacity_items": 8
        },
        {
            "license_plate": "DEF-456",
            "make": "Ford",
            "model": "Focus",
            "capacity_kg": 45,
            "capacity_items": 9
        }
    ]
    
    created_drivers = []
    created_vehicles = []
    
    # Create drivers
    print("\nCreating drivers...")
    for driver_data in drivers_data:
        try:
            driver_id = create_driver(**driver_data)
            created_drivers.append(driver_id)
            print(f"  ✓ Created driver: {driver_id} ({driver_data['name']})")
        except ValueError as e:
            print(f"  ⚠ Skipped {driver_data['email']}: {e}")
    
    # Create vehicles
    print("\nCreating vehicles...")
    for vehicle_data in vehicles_data:
        vehicle_id = create_vehicle(**vehicle_data)
        created_vehicles.append(vehicle_id)
        print(f"  ✓ Created vehicle: {vehicle_id} ({vehicle_data['make']} {vehicle_data['model']})")
    
    # Assign drivers to vehicles
    print("\nAssigning drivers to vehicles...")
    for i, driver_id in enumerate(created_drivers):
        if i < len(created_vehicles):
            vehicle_id = created_vehicles[i]
            assign_driver_to_vehicle(driver_id, vehicle_id)
            print(f"  ✓ Assigned {driver_id} to {vehicle_id}")
    
    # Summary
    print("\n" + "=" * 50)
    print("Summary:")
    print(f"  Drivers created: {len(created_drivers)}")
    print(f"  Vehicles created: {len(created_vehicles)}")
    print("\nTest credentials:")
    print("  Email: john@example.com")
    print("  Password: password123")
    print("\nYou can now:")
    print("  1. Login to driver app with these credentials")
    print("  2. Test route optimization API")
    print("  3. Test real-time tracking")


def show_current_data():
    """Show all existing drivers and vehicles"""
    print("\nCurrent Data:")
    print("=" * 50)
    
    drivers = get_drivers()
    vehicles = get_vehicles()
    
    print(f"\nDrivers ({len(drivers)}):")
    for driver in drivers:
        print(f"  {driver['driver_id']}: {driver['name']} ({driver['email']}) - {driver['status']}")
        if driver['vehicle_id']:
            print(f"    → Assigned to vehicle: {driver['vehicle_id']}")
    
    print(f"\nVehicles ({len(vehicles)}):")
    for vehicle in vehicles:
        print(f"  {vehicle['vehicle_id']}: {vehicle['make']} {vehicle['model']} ({vehicle['license_plate']})")
        print(f"    → Capacity: {vehicle['capacity_items']} items, {vehicle['capacity_kg']} kg")


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Manage sample data for delivery platform')
    parser.add_argument('--show', action='store_true', help='Show current data')
    parser.add_argument('--create', action='store_true', help='Create sample data')
    
    args = parser.parse_args()
    
    if args.show:
        show_current_data()
    elif args.create:
        create_sample_data()
    else:
        # Default: create sample data
        create_sample_data()
        show_current_data()
