"""
Setup Employee Passwords
Run this script to set passwords for existing employees
"""

from employee_system import set_employee_password, get_employee_connection, init_employee_system

def setup_employee_passwords():
    """Set up passwords for all employees"""
    
    print("Employee Password Setup")
    print("=" * 50)
    
    # Initialize system
    init_employee_system()
    
    # Get all employees
    with get_employee_connection() as conn:
        employees = conn.execute(
            "SELECT employee_id, first_name, last_name, email FROM employees WHERE status='active'"
        ).fetchall()
    
    if not employees:
        print("\nNo employees found!")
        print("Please add employees through the admin dashboard first.")
        return
    
    print(f"\nFound {len(employees)} employees:\n")
    
    for emp in employees:
        print(f"{emp['employee_id']}: {emp['first_name']} {emp['last_name']} ({emp['email']})")
    
    print("\n" + "=" * 50)
    print("Setting up passwords...")
    print("=" * 50 + "\n")
    
    for emp in employees:
        # Set default password as "password123" for all employees
        # They should change this after first login
        default_password = "password123"
        
        set_employee_password(emp['employee_id'], default_password)
        print(f"✓ Set password for {emp['first_name']} {emp['last_name']}")
        print(f"  Email: {emp['email']}")
        print(f"  Password: {default_password}")
        print()
    
    print("=" * 50)
    print("Setup Complete!")
    print("=" * 50)
    print("\nAll employees can now log in at:")
    print("http://localhost:5001/employee/login")
    print("\nDefault password for all: password123")
    print("(They should change this after first login)")


if __name__ == '__main__':
    setup_employee_passwords()
