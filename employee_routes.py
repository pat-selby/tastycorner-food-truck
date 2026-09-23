"""
Employee Routes for Flask App
Add these routes to your app.py to enable employee features

To integrate:
1. Add at the top of app.py:
   from employee_routes import register_employee_routes
   
2. After creating the app:
   register_employee_routes(app)
"""

from flask import render_template, request, redirect, url_for, session, flash, jsonify
from employee_system import *
from functools import wraps


def employee_login_required(f):
    """Decorator to require employee login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'employee_id' not in session:
            flash('Please log in to access this page', 'error')
            return redirect(url_for('employee_login'))
        return f(*args, **kwargs)
    return decorated_function


def register_employee_routes(app):
    """Register all employee routes with the Flask app"""
    
    # Initialize employee system
    init_employee_system()
    
    # ==================== Employee Authentication ====================
    
    @app.route('/employee/login', methods=['GET', 'POST'])
    def employee_login():
        """Employee login page"""
        if request.method == 'POST':
            email = request.form.get('email')
            password = request.form.get('password')
            
            employee = verify_employee_login(email, password)
            if employee:
                session['employee_id'] = employee['employee_id']
                session['employee_name'] = f"{employee['first_name']} {employee['last_name']}"
                session['employee_role'] = employee['job_title']
                flash(f"Welcome back, {employee['first_name']}!", 'success')
                return redirect(url_for('employee_dashboard'))
            else:
                flash('Invalid email or password', 'error')
        
        return render_template('employee/login.html')
    
    
    @app.route('/employee/logout')
    def employee_logout():
        """Employee logout"""
        # Auto clock out if still clocked in
        if 'employee_id' in session:
            current_shift = get_current_shift(session['employee_id'])
            if current_shift:
                clock_out(session['employee_id'], notes="Auto clock-out on logout")
        
        session.pop('employee_id', None)
        session.pop('employee_name', None)
        session.pop('employee_role', None)
        flash('You have been logged out', 'info')
        return redirect(url_for('employee_login'))
    
    
    # ==================== Employee Dashboard ====================
    
    @app.route('/employee/dashboard')
    @employee_login_required
    def employee_dashboard():
        """Employee dashboard"""
        employee_id = session['employee_id']
        
        # Get employee info
        employee = get_employee_by_id(employee_id)
        
        # Get current shift status
        current_shift = get_current_shift(employee_id)
        
        # Get today's schedule
        today = datetime.now().strftime('%Y-%m-%d')
        schedule = get_employee_schedule(employee_id, today, today)
        
        # Get this week's stats
        week_start = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
        stats = get_employee_stats(employee_id, week_start)
        
        # Get recent timesheet
        timesheet = get_employee_timesheet(employee_id)[:5]  # Last 5 shifts
        
        return render_template('employee/dashboard.html',
                             employee=employee,
                             current_shift=current_shift,
                             schedule=schedule,
                             stats=stats,
                             timesheet=timesheet)
    
    
    # ==================== Time Clock ====================
    
    @app.route('/employee/clock-in', methods=['POST'])
    @employee_login_required
    def employee_clock_in():
        """Clock in"""
        employee_id = session['employee_id']
        notes = request.form.get('notes', '')
        
        result = clock_in(employee_id, notes)
        
        if result['success']:
            flash(result['message'], 'success')
        else:
            flash(result['error'], 'error')
        
        return redirect(url_for('employee_dashboard'))
    
    
    @app.route('/employee/clock-out', methods=['POST'])
    @employee_login_required
    def employee_clock_out():
        """Clock out"""
        employee_id = session['employee_id']
        notes = request.form.get('notes', '')
        
        result = clock_out(employee_id, notes)
        
        if result['success']:
            flash(f"{result['message']} - Total hours: {result['total_hours']}", 'success')
        else:
            flash(result['error'], 'error')
        
        return redirect(url_for('employee_dashboard'))
    
    
    @app.route('/employee/start-break', methods=['POST'])
    @employee_login_required
    def employee_start_break():
        """Start break"""
        employee_id = session['employee_id']
        result = start_break(employee_id)
        
        if result['success']:
            flash(result['message'], 'success')
        else:
            flash(result['error'], 'error')
        
        return redirect(url_for('employee_dashboard'))
    
    
    @app.route('/employee/end-break', methods=['POST'])
    @employee_login_required
    def employee_end_break():
        """End break"""
        employee_id = session['employee_id']
        result = end_break(employee_id)
        
        if result['success']:
            flash(result['message'], 'success')
        else:
            flash(result['error'], 'error')
        
        return redirect(url_for('employee_dashboard'))
    
    
    # ==================== Timesheet ====================
    
    @app.route('/employee/timesheet')
    @employee_login_required
    def employee_timesheet():
        """View full timesheet"""
        employee_id = session['employee_id']
        
        # Get date range from query params or default to last 30 days
        end_date = request.args.get('end_date', datetime.now().strftime('%Y-%m-%d'))
        start_date = request.args.get('start_date', 
                                     (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d'))
        
        timesheet = get_employee_timesheet(employee_id, start_date, end_date)
        stats = get_employee_stats(employee_id, start_date, end_date)
        
        return render_template('employee/timesheet.html',
                             timesheet=timesheet,
                             stats=stats,
                             start_date=start_date,
                             end_date=end_date)
    
    
    # ==================== Schedule ====================
    
    @app.route('/employee/schedule')
    @employee_login_required
    def employee_schedule():
        """View schedule"""
        employee_id = session['employee_id']
        
        # Get next 2 weeks
        start_date = datetime.now().strftime('%Y-%m-%d')
        end_date = (datetime.now() + timedelta(days=14)).strftime('%Y-%m-%d')
        
        schedule = get_employee_schedule(employee_id, start_date, end_date)
        
        return render_template('employee/schedule.html', schedule=schedule)
    
    
    # ==================== Time Off Requests ====================
    
    @app.route('/employee/time-off', methods=['GET', 'POST'])
    @employee_login_required
    def employee_time_off():
        """Time off requests"""
        employee_id = session['employee_id']
        
        if request.method == 'POST':
            start_date = request.form.get('start_date')
            end_date = request.form.get('end_date')
            reason = request.form.get('reason')
            
            result = create_time_off_request(employee_id, start_date, end_date, reason)
            flash(result['message'], 'success')
            return redirect(url_for('employee_time_off'))
        
        requests_list = get_time_off_requests(employee_id=employee_id)
        
        return render_template('employee/time_off.html', requests=requests_list)
    
    
    # ==================== Admin: Schedule Management ====================
    
    @app.route('/admin/schedule', methods=['GET', 'POST'])
    def admin_schedule():
        """Admin schedule management"""
        if 'admin_logged_in' not in session and 'employee_role' not in session:
            flash('Admin access required', 'error')
            return redirect(url_for('employee_login'))
        
        if request.method == 'POST':
            employee_id = request.form.get('employee_id')
            shift_date = request.form.get('shift_date')
            shift_start = request.form.get('shift_start')
            shift_end = request.form.get('shift_end')
            position = request.form.get('position')
            notes = request.form.get('notes')
            created_by = session.get('employee_name', 'Admin')
            
            result = create_schedule(employee_id, shift_date, shift_start, shift_end, 
                                   position, notes, created_by)
            flash(result['message'], 'success')
            return redirect(url_for('admin_schedule'))
        
        # Get all schedules for next 2 weeks
        start_date = datetime.now().strftime('%Y-%m-%d')
        end_date = (datetime.now() + timedelta(days=14)).strftime('%Y-%m-%d')
        
        schedules = get_all_schedules(start_date, end_date)
        
        # Get all employees for dropdown
        with get_employee_connection() as conn:
            employees = conn.execute(
                "SELECT employee_id, first_name, last_name, job_title FROM employees WHERE status='active' ORDER BY first_name"
            ).fetchall()
            employees = [dict(emp) for emp in employees]
        
        return render_template('admin/schedule.html', 
                             schedules=schedules,
                             employees=employees)
    
    
    @app.route('/admin/schedule/delete/<int:schedule_id>', methods=['POST'])
    def admin_delete_schedule(schedule_id):
        """Delete schedule"""
        if 'admin_logged_in' not in session and 'employee_role' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        result = delete_schedule(schedule_id)
        flash('Schedule deleted', 'success')
        return redirect(url_for('admin_schedule'))
    
    
    # ==================== Admin: Time Off Management ====================
    
    @app.route('/admin/time-off')
    def admin_time_off():
        """Admin time off management"""
        if 'admin_logged_in' not in session and 'employee_role' not in session:
            flash('Admin access required', 'error')
            return redirect(url_for('employee_login'))
        
        status_filter = request.args.get('status', 'pending')
        requests_list = get_time_off_requests(status=status_filter if status_filter != 'all' else None)
        
        return render_template('admin/time_off.html', requests=requests_list, status_filter=status_filter)
    
    
    @app.route('/admin/time-off/approve/<int:request_id>', methods=['POST'])
    def admin_approve_time_off(request_id):
        """Approve time off request"""
        if 'admin_logged_in' not in session and 'employee_role' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        approved_by = session.get('employee_name', 'Admin')
        result = approve_time_off_request(request_id, approved_by)
        flash(result['message'], 'success')
        return redirect(url_for('admin_time_off'))
    
    
    @app.route('/admin/time-off/deny/<int:request_id>', methods=['POST'])
    def admin_deny_time_off(request_id):
        """Deny time off request"""
        if 'admin_logged_in' not in session and 'employee_role' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        approved_by = session.get('employee_name', 'Admin')
        result = deny_time_off_request(request_id, approved_by)
        flash(result['message'], 'success')
        return redirect(url_for('admin_time_off'))
    
    
    # ==================== API Endpoints ====================
    
    @app.route('/api/employee/current-shift')
    @employee_login_required
    def api_current_shift():
        """Get current shift status (for AJAX)"""
        employee_id = session['employee_id']
        shift = get_current_shift(employee_id)
        
        if shift:
            # Calculate elapsed time
            clock_in_time = datetime.fromisoformat(shift['clock_in'])
            elapsed_seconds = (datetime.now() - clock_in_time).total_seconds()
            
            return jsonify({
                'clocked_in': True,
                'status': shift['status'],
                'clock_in': shift['clock_in'],
                'elapsed_seconds': int(elapsed_seconds),
                'on_break': shift['status'] == 'on_break'
            })
        
        return jsonify({'clocked_in': False})
