"""
Create Sample Employees
Run this to add sample employees to test the employee system
"""

from employee_system import get_employee_connection, set_employee_password
from datetime import datetime

def create_sample_employees():
    """Create sample employees for testing"""
    
    print("Creating Sample Employees")
    print("=" * 50)
    
    employees = [
        {
            'employee_id': 'EMP001',
            'first_name': 'John',
            'last_name': 'Smith',
            'email': 'john.smith@tastycorner.com',
            'job_title': 'Chef',
            'hourly_rate': 18.50,
            'mobile': '555-0101',
            'password': 'password123'
        },
        {
            'employee_id': 'EMP002',
            'first_name': 'Sarah',
            'last_name': 'Johnson',
            'email': 'sarah.johnson@tastycorner.com',
            'job_title': 'Server',
            'hourly_rate': 15.00,
            'mobile': '555-0102',
            'password': 'password123'
        },
        {
            'employee_id': 'EMP003',
            'first_name': 'Mike',
            'last_name': 'Davis',
            'email': 'mike.davis@tastycorner.com',
            'job_title': 'Delivery Driver',
            'hourly_rate': 16.00,
            'mobile': '555-0103',
            'password': 'password123'
        },
        {
            'employee_id': 'EMP004',
            'first_name': 'Emily',
            'last_name': 'Brown',
            'email': 'emily.brown@tastycorner.com',
            'job_title': 'Manager',
            'hourly_rate': 22.00,
            'mobile': '555-0104',
            'password': 'password123'
        },
        {
            'employee_id': 'EMP005',
            'first_name': 'David',
            'last_name': 'Wilson',
            'email': 'david.wilson@tastycorner.com',
            'job_title': 'Cashier',
            'hourly_rate': 14.50,
            'mobile': '555-0105',
            'password': 'password123'
        }
    ]
    
    with get_employee_connection() as conn:
        for emp in employees:
            try:
                # Insert employee
                conn.execute('''
                    INSERT INTO employees 
                    (employee_id, first_name, last_name, email, job_title, hourly_rate, mobile, status, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, 'active', ?)
                ''', (
                    emp['employee_id'],
                    emp['first_name'],
                    emp['last_name'],
                    emp['email'],
                    emp['job_title'],
                    emp['hourly_rate'],
                    emp['mobile'],
                    datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                ))
                
                # Set password
                set_employee_password(emp['employee_id'], emp['password'])
                
                print(f"✓ Created: {emp['first_name']} {emp['last_name']}")
                print(f"  Email: {emp['email']}")
                print(f"  Job: {emp['job_title']}")
                print(f"  Rate: ${emp['hourly_rate']}/hr")
                print()
                
            except Exception as e:
                print(f"✗ Error creating {emp['first_name']} {emp['last_name']}: {e}")
        
        conn.commit()
    
    print("=" * 50)
    print("Sample Employees Created!")
    print("=" * 50)
    print("\nLogin at: http://localhost:5001/employee/login")
    print("\nTest Credentials:")
    print("  Email: john.smith@tastycorner.com")
    print("  Password: password123")
    print("\nAll employees use password: password123")


if __name__ == '__main__':
    create_sample_employees()
