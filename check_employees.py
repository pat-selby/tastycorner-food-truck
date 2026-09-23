"""
Quick Employee Check and Add
"""

from employee_system import get_employee_connection, set_employee_password
from datetime import datetime
import time

# Wait a moment for any database locks to clear
time.sleep(2)

print("Checking for existing employees...")
print("=" * 50)

with get_employee_connection() as conn:
    employees = conn.execute(
        "SELECT employee_id, first_name, last_name, email, job_title, password_hash FROM employees WHERE status='active'"
    ).fetchall()
    
    if employees:
        print(f"\nFound {len(employees)} existing employees:\n")
        for emp in employees:
            has_password = "✓" if emp['password_hash'] else "✗"
            print(f"{emp['employee_id']}: {emp['first_name']} {emp['last_name']}")
            print(f"  Email: {emp['email']}")
            print(f"  Job: {emp['job_title']}")
            print(f"  Password set: {has_password}")
            print()
        
        # Set passwords for employees without them
        print("\nSetting passwords for employees...")
        for emp in employees:
            if not emp['password_hash']:
                set_employee_password(emp['employee_id'], 'password123')
                print(f"✓ Set password for {emp['first_name']} {emp['last_name']}")
        
        conn.commit()
        
        print("\n" + "=" * 50)
        print("LOGIN CREDENTIALS")
        print("=" * 50)
        first_emp = employees[0]
        print(f"\nURL: http://localhost:5001/employee/login")
        print(f"Email: {first_emp['email']}")
        print(f"Password: password123")
        
    else:
        print("\nNo employees found. Adding a sample employee...\n")
        
        # Add one sample employee
        try:
            conn.execute('''
                INSERT INTO employees 
                (employee_id, first_name, last_name, email, job_title, hourly_rate, mobile, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, 'active', ?)
            ''', (
                'EMP001',
                'John',
                'Smith',
                'john.smith@tastycorner.com',
                'Chef',
                18.50,
                '555-0101',
                datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            ))
            conn.commit()
            
            # Set password
            set_employee_password('EMP001', 'password123')
            
            print("✓ Created sample employee!")
            print("\n" + "=" * 50)
            print("LOGIN CREDENTIALS")
            print("=" * 50)
            print(f"\nURL: http://localhost:5001/employee/login")
            print(f"Email: john.smith@tastycorner.com")
            print(f"Password: password123")
            print(f"\nEmployee Details:")
            print(f"  Name: John Smith")
            print(f"  Job: Chef")
            print(f"  Hourly Rate: $18.50")
            
        except Exception as e:
            print(f"Error: {e}")
            print("\nTry stopping the app first (Ctrl+C), then run this script.")
