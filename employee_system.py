"""
Employee Management System
Handles employee login, time tracking, scheduling, and dashboards
"""

import sqlite3
import os
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash, check_password_hash

DATA_DIR = 'data'
EMPLOYEES_DB = os.path.join(DATA_DIR, 'employees.db')


def get_employee_connection():
    """Get SQLite connection for employee database"""
    conn = sqlite3.connect(EMPLOYEES_DB)
    conn.row_factory = sqlite3.Row
    return conn


def init_employee_system():
    """Initialize all employee-related tables"""
    os.makedirs(DATA_DIR, exist_ok=True)
    
    with get_employee_connection() as conn:
        # Employees table (enhance existing)
        conn.execute('''
            CREATE TABLE IF NOT EXISTS employees (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_id TEXT UNIQUE NOT NULL,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT,
                gender TEXT,
                dob TEXT,
                mobile TEXT,
                address TEXT,
                job_title TEXT,
                hourly_rate REAL DEFAULT 15.00,
                notes TEXT,
                status TEXT DEFAULT 'active',
                created_at TEXT NOT NULL
            )
        ''')
        
        # Add password_hash column if it doesn't exist
        existing_columns = {row['name'] for row in conn.execute("PRAGMA table_info(employees)")}
        if 'password_hash' not in existing_columns:
            conn.execute("ALTER TABLE employees ADD COLUMN password_hash TEXT")
        if 'hourly_rate' not in existing_columns:
            conn.execute("ALTER TABLE employees ADD COLUMN hourly_rate REAL DEFAULT 15.00")
        
        # Time clock table
        conn.execute('''
            CREATE TABLE IF NOT EXISTS time_clock (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_id TEXT NOT NULL,
                clock_in TIMESTAMP NOT NULL,
                clock_out TIMESTAMP,
                break_start TIMESTAMP,
                break_end TIMESTAMP,
                total_hours REAL,
                notes TEXT,
                status TEXT DEFAULT 'clocked_in',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (employee_id) REFERENCES employees(employee_id)
            )
        ''')
        
        # Schedules table
        conn.execute('''
            CREATE TABLE IF NOT EXISTS schedules (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_id TEXT NOT NULL,
                shift_date DATE NOT NULL,
                shift_start TIME NOT NULL,
                shift_end TIME NOT NULL,
                position TEXT,
                notes TEXT,
                status TEXT DEFAULT 'scheduled',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                created_by TEXT,
                FOREIGN KEY (employee_id) REFERENCES employees(employee_id)
            )
        ''')
        
        # Time off requests table
        conn.execute('''
            CREATE TABLE IF NOT EXISTS time_off_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_id TEXT NOT NULL,
                request_date DATE NOT NULL,
                start_date DATE NOT NULL,
                end_date DATE NOT NULL,
                reason TEXT,
                status TEXT DEFAULT 'pending',
                approved_by TEXT,
                approved_at TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (employee_id) REFERENCES employees(employee_id)
            )
        ''')
        
        conn.commit()


# ==================== Employee Authentication ====================

def set_employee_password(employee_id, password):
    """Set password for employee"""
    password_hash = generate_password_hash(password)
    with get_employee_connection() as conn:
        conn.execute(
            "UPDATE employees SET password_hash = ? WHERE employee_id = ?",
            (password_hash, employee_id)
        )
        conn.commit()


def verify_employee_login(email, password):
    """Verify employee login credentials"""
    with get_employee_connection() as conn:
        employee = conn.execute(
            "SELECT * FROM employees WHERE email = ? AND status = 'active'",
            (email,)
        ).fetchone()
        
        if employee and employee['password_hash']:
            if check_password_hash(employee['password_hash'], password):
                return dict(employee)
        return None


def get_employee_by_id(employee_id):
    """Get employee by ID"""
    with get_employee_connection() as conn:
        employee = conn.execute(
            "SELECT * FROM employees WHERE employee_id = ?",
            (employee_id,)
        ).fetchone()
        return dict(employee) if employee else None


# ==================== Time Clock Functions ====================

def clock_in(employee_id, notes=None):
    """Clock in employee"""
    # Check if already clocked in
    current_shift = get_current_shift(employee_id)
    if current_shift:
        return {'success': False, 'error': 'Already clocked in'}
    
    with get_employee_connection() as conn:
        conn.execute('''
            INSERT INTO time_clock (employee_id, clock_in, status, notes)
            VALUES (?, ?, 'clocked_in', ?)
        ''', (employee_id, datetime.now().isoformat(), notes))
        conn.commit()
    
    return {'success': True, 'message': 'Clocked in successfully'}


def clock_out(employee_id, notes=None):
    """Clock out employee"""
    current_shift = get_current_shift(employee_id)
    if not current_shift:
        return {'success': False, 'error': 'Not currently clocked in'}
    
    clock_in_time = datetime.fromisoformat(current_shift['clock_in'])
    clock_out_time = datetime.now()
    
    # Calculate total hours (subtract break time if any)
    total_hours = (clock_out_time - clock_in_time).total_seconds() / 3600
    
    if current_shift['break_start'] and current_shift['break_end']:
        break_start = datetime.fromisoformat(current_shift['break_start'])
        break_end = datetime.fromisoformat(current_shift['break_end'])
        break_hours = (break_end - break_start).total_seconds() / 3600
        total_hours -= break_hours
    
    with get_employee_connection() as conn:
        conn.execute('''
            UPDATE time_clock 
            SET clock_out = ?, total_hours = ?, status = 'clocked_out', notes = ?
            WHERE id = ?
        ''', (clock_out_time.isoformat(), total_hours, notes, current_shift['id']))
        conn.commit()
    
    return {
        'success': True,
        'message': 'Clocked out successfully',
        'total_hours': round(total_hours, 2)
    }


def start_break(employee_id):
    """Start break for employee"""
    current_shift = get_current_shift(employee_id)
    if not current_shift:
        return {'success': False, 'error': 'Not currently clocked in'}
    
    if current_shift['break_start']:
        return {'success': False, 'error': 'Break already started'}
    
    with get_employee_connection() as conn:
        conn.execute('''
            UPDATE time_clock 
            SET break_start = ?, status = 'on_break'
            WHERE id = ?
        ''', (datetime.now().isoformat(), current_shift['id']))
        conn.commit()
    
    return {'success': True, 'message': 'Break started'}


def end_break(employee_id):
    """End break for employee"""
    current_shift = get_current_shift(employee_id)
    if not current_shift:
        return {'success': False, 'error': 'Not currently clocked in'}
    
    if not current_shift['break_start']:
        return {'success': False, 'error': 'Break not started'}
    
    if current_shift['break_end']:
        return {'success': False, 'error': 'Break already ended'}
    
    with get_employee_connection() as conn:
        conn.execute('''
            UPDATE time_clock 
            SET break_end = ?, status = 'clocked_in'
            WHERE id = ?
        ''', (datetime.now().isoformat(), current_shift['id']))
        conn.commit()
    
    return {'success': True, 'message': 'Break ended'}


def get_current_shift(employee_id):
    """Get current active shift for employee"""
    with get_employee_connection() as conn:
        shift = conn.execute('''
            SELECT * FROM time_clock 
            WHERE employee_id = ? AND clock_out IS NULL
            ORDER BY clock_in DESC LIMIT 1
        ''', (employee_id,)).fetchone()
        return dict(shift) if shift else None


def get_employee_timesheet(employee_id, start_date=None, end_date=None):
    """Get timesheet for employee"""
    if not start_date:
        start_date = (datetime.now() - timedelta(days=14)).strftime('%Y-%m-%d')
    if not end_date:
        end_date = datetime.now().strftime('%Y-%m-%d')
    
    with get_employee_connection() as conn:
        shifts = conn.execute('''
            SELECT * FROM time_clock 
            WHERE employee_id = ? 
            AND DATE(clock_in) BETWEEN ? AND ?
            ORDER BY clock_in DESC
        ''', (employee_id, start_date, end_date)).fetchall()
        
        return [dict(shift) for shift in shifts]


# ==================== Scheduling Functions ====================

def create_schedule(employee_id, shift_date, shift_start, shift_end, position=None, notes=None, created_by=None):
    """Create a schedule for employee"""
    with get_employee_connection() as conn:
        conn.execute('''
            INSERT INTO schedules (employee_id, shift_date, shift_start, shift_end, position, notes, created_by)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (employee_id, shift_date, shift_start, shift_end, position, notes, created_by))
        conn.commit()
    
    return {'success': True, 'message': 'Schedule created'}


def get_employee_schedule(employee_id, start_date=None, end_date=None):
    """Get schedule for employee"""
    if not start_date:
        start_date = datetime.now().strftime('%Y-%m-%d')
    if not end_date:
        end_date = (datetime.now() + timedelta(days=14)).strftime('%Y-%m-%d')
    
    with get_employee_connection() as conn:
        schedules = conn.execute('''
            SELECT * FROM schedules 
            WHERE employee_id = ? 
            AND shift_date BETWEEN ? AND ?
            ORDER BY shift_date, shift_start
        ''', (employee_id, start_date, end_date)).fetchall()
        
        return [dict(schedule) for schedule in schedules]


def get_all_schedules(start_date=None, end_date=None):
    """Get all schedules for all employees"""
    if not start_date:
        start_date = datetime.now().strftime('%Y-%m-%d')
    if not end_date:
        end_date = (datetime.now() + timedelta(days=14)).strftime('%Y-%m-%d')
    
    with get_employee_connection() as conn:
        schedules = conn.execute('''
            SELECT s.*, e.first_name, e.last_name, e.job_title
            FROM schedules s
            JOIN employees e ON s.employee_id = e.employee_id
            WHERE s.shift_date BETWEEN ? AND ?
            ORDER BY s.shift_date, s.shift_start
        ''', (start_date, end_date)).fetchall()
        
        return [dict(schedule) for schedule in schedules]


def update_schedule_status(schedule_id, status):
    """Update schedule status (scheduled, completed, cancelled, no_show)"""
    with get_employee_connection() as conn:
        conn.execute('''
            UPDATE schedules SET status = ? WHERE id = ?
        ''', (status, schedule_id))
        conn.commit()
    
    return {'success': True}


def delete_schedule(schedule_id):
    """Delete a schedule"""
    with get_employee_connection() as conn:
        conn.execute('DELETE FROM schedules WHERE id = ?', (schedule_id,))
        conn.commit()
    
    return {'success': True}


# ==================== Time Off Requests ====================

def create_time_off_request(employee_id, start_date, end_date, reason):
    """Create time off request"""
    with get_employee_connection() as conn:
        conn.execute('''
            INSERT INTO time_off_requests (employee_id, request_date, start_date, end_date, reason)
            VALUES (?, ?, ?, ?, ?)
        ''', (employee_id, datetime.now().strftime('%Y-%m-%d'), start_date, end_date, reason))
        conn.commit()
    
    return {'success': True, 'message': 'Time off request submitted'}


def get_time_off_requests(employee_id=None, status=None):
    """Get time off requests"""
    with get_employee_connection() as conn:
        query = '''
            SELECT t.*, e.first_name, e.last_name
            FROM time_off_requests t
            JOIN employees e ON t.employee_id = e.employee_id
            WHERE 1=1
        '''
        params = []
        
        if employee_id:
            query += ' AND t.employee_id = ?'
            params.append(employee_id)
        
        if status:
            query += ' AND t.status = ?'
            params.append(status)
        
        query += ' ORDER BY t.created_at DESC'
        
        requests = conn.execute(query, params).fetchall()
        return [dict(req) for req in requests]


def approve_time_off_request(request_id, approved_by):
    """Approve time off request"""
    with get_employee_connection() as conn:
        conn.execute('''
            UPDATE time_off_requests 
            SET status = 'approved', approved_by = ?, approved_at = ?
            WHERE id = ?
        ''', (approved_by, datetime.now().isoformat(), request_id))
        conn.commit()
    
    return {'success': True, 'message': 'Time off request approved'}


def deny_time_off_request(request_id, approved_by):
    """Deny time off request"""
    with get_employee_connection() as conn:
        conn.execute('''
            UPDATE time_off_requests 
            SET status = 'denied', approved_by = ?, approved_at = ?
            WHERE id = ?
        ''', (approved_by, datetime.now().isoformat(), request_id))
        conn.commit()
    
    return {'success': True, 'message': 'Time off request denied'}


# ==================== Statistics ====================

def get_employee_stats(employee_id, start_date=None, end_date=None):
    """Get employee statistics"""
    if not start_date:
        start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
    if not end_date:
        end_date = datetime.now().strftime('%Y-%m-%d')
    
    with get_employee_connection() as conn:
        # Total hours worked
        result = conn.execute('''
            SELECT SUM(total_hours) as total_hours, COUNT(*) as shifts_worked
            FROM time_clock
            WHERE employee_id = ? 
            AND DATE(clock_in) BETWEEN ? AND ?
            AND clock_out IS NOT NULL
        ''', (employee_id, start_date, end_date)).fetchone()
        
        total_hours = result['total_hours'] or 0
        shifts_worked = result['shifts_worked'] or 0
        
        # Get hourly rate
        employee = get_employee_by_id(employee_id)
        hourly_rate = employee.get('hourly_rate', 15.00) if employee else 15.00
        
        # Calculate earnings
        total_earnings = total_hours * hourly_rate
        
        return {
            'total_hours': round(total_hours, 2),
            'shifts_worked': shifts_worked,
            'hourly_rate': hourly_rate,
            'total_earnings': round(total_earnings, 2),
            'average_hours_per_shift': round(total_hours / shifts_worked, 2) if shifts_worked > 0 else 0
        }
