# Employee Management System - Integration Guide

## 🎯 What Was Added

A complete employee management system with:
- ✅ Employee login & authentication
- ✅ Time clock (clock in/out, breaks)
- ✅ Scheduling system
- ✅ Timesheet tracking
- ✅ Time off requests
- ✅ Admin schedule management
- ✅ Employee dashboards for all staff

---

## 🚀 Quick Setup (3 Steps)

### Step 1: Add to app.py

Add these lines to your `app.py`:

**At the top (after imports):**
```python
from employee_routes import register_employee_routes
```

**After creating the Flask app (around line 20):**
```python
app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this-in-production'

# Register employee routes
register_employee_routes(app)
```

### Step 2: Set Up Employee Passwords

Run this command:
```bash
python setup_employee_passwords.py
```

This will set the default password `password123` for all existing employees.

### Step 3: Restart Your App

```bash
# Stop the current app (Ctrl+C)
# Then restart:
python app.py
```

---

## 📱 Access Employee Portal

**Employee Login:**
http://localhost:5001/employee/login

**Default Credentials:**
- Email: (any employee email from your database)
- Password: `password123`

---

## 🎨 Features Overview

### For Employees

#### 1. **Dashboard** (`/employee/dashboard`)
- Clock in/out with one click
- Live elapsed time counter
- Weekly stats (hours, shifts, earnings)
- Today's schedule
- Recent timesheet

#### 2. **Time Clock**
- **Clock In** - Start your shift
- **Clock Out** - End your shift (calculates total hours)
- **Start Break** - Take a break (time not counted)
- **End Break** - Resume work

#### 3. **Timesheet** (`/employee/timesheet`)
- View all past shifts
- Filter by date range
- See total hours and earnings
- Export capability (future)

#### 4. **Schedule** (`/employee/schedule`)
- View upcoming shifts (next 2 weeks)
- See shift times and positions
- Get notifications (future)

#### 5. **Time Off Requests** (`/employee/time-off`)
- Request time off
- View request status (pending/approved/denied)
- See approval history

### For Admins/Managers

#### 1. **Schedule Management** (`/admin/schedule`)
- Create shifts for employees
- Assign positions
- View all schedules
- Delete/modify shifts

#### 2. **Time Off Management** (`/admin/time-off`)
- View all time off requests
- Approve/deny requests
- Filter by status

---

## 📊 Database Tables Created

The system automatically creates these tables:

### 1. **employees** (enhanced)
- Added `password_hash` column
- Added `hourly_rate` column

### 2. **time_clock** (new)
- Tracks clock in/out times
- Records breaks
- Calculates total hours

### 3. **schedules** (new)
- Stores employee shifts
- Tracks shift dates and times
- Records positions

### 4. **time_off_requests** (new)
- Manages vacation/sick leave requests
- Tracks approval status
- Records approver

---

## 🔐 Security Features

- ✅ Password hashing (Werkzeug)
- ✅ Session-based authentication
- ✅ Login required decorators
- ✅ Auto clock-out on logout
- ✅ Role-based access (employee vs admin)

---

## 💡 Usage Examples

### Employee Workflow

1. **Start of Shift:**
   - Go to `/employee/login`
   - Enter email and password
   - Click "Clock In" on dashboard
   - Timer starts automatically

2. **During Shift:**
   - Take breaks as needed
   - View today's schedule
   - Check timesheet

3. **End of Shift:**
   - Click "Clock Out"
   - See total hours worked
   - Logout

### Admin Workflow

1. **Create Schedule:**
   - Go to `/admin/schedule`
   - Select employee
   - Choose date and time
   - Assign position
   - Save

2. **Manage Time Off:**
   - Go to `/admin/time-off`
   - Review pending requests
   - Approve or deny
   - Employee gets notified

---

## 🎯 API Endpoints

### Employee Endpoints
- `GET /employee/login` - Login page
- `POST /employee/login` - Process login
- `GET /employee/logout` - Logout
- `GET /employee/dashboard` - Main dashboard
- `POST /employee/clock-in` - Clock in
- `POST /employee/clock-out` - Clock out
- `POST /employee/start-break` - Start break
- `POST /employee/end-break` - End break
- `GET /employee/timesheet` - View timesheet
- `GET /employee/schedule` - View schedule
- `GET /employee/time-off` - Time off requests
- `POST /employee/time-off` - Submit request

### Admin Endpoints
- `GET /admin/schedule` - Schedule management
- `POST /admin/schedule` - Create schedule
- `POST /admin/schedule/delete/<id>` - Delete schedule
- `GET /admin/time-off` - Time off management
- `POST /admin/time-off/approve/<id>` - Approve request
- `POST /admin/time-off/deny/<id>` - Deny request

### AJAX Endpoints
- `GET /api/employee/current-shift` - Get current shift status (JSON)

---

## 🎨 Customization

### Change Default Password

Edit `setup_employee_passwords.py`:
```python
default_password = "your_custom_password"
```

### Change Hourly Rate

Update in admin dashboard or directly in database:
```sql
UPDATE employees SET hourly_rate = 18.50 WHERE employee_id = 'EMP001';
```

### Add More Job Titles

Already supported! The system uses the `job_title` field from your existing employee database.

---

## 📱 Mobile-Friendly

The employee dashboard is fully responsive and works great on:
- 📱 Smartphones
- 📱 Tablets
- 💻 Desktop computers

Employees can clock in/out from their phones!

---

## 🔧 Troubleshooting

### "No employees found"

Add employees through your existing admin dashboard first, then run `setup_employee_passwords.py`.

### "Invalid email or password"

Make sure you've run `setup_employee_passwords.py` to set passwords.

### "Already clocked in"

Employee is already clocked in. They need to clock out first.

### Time not updating

Refresh the page or check browser console for JavaScript errors.

---

## 📈 Future Enhancements

Planned features:
- [ ] Email notifications for schedule changes
- [ ] SMS reminders for upcoming shifts
- [ ] Overtime tracking and alerts
- [ ] Performance reviews
- [ ] Tip tracking and distribution
- [ ] Shift swap requests
- [ ] Mobile app (React Native)

---

## 🎓 For Your Class Project

This demonstrates:
- ✅ **Database Design** - Multiple related tables
- ✅ **Authentication** - Secure login system
- ✅ **CRUD Operations** - Create, Read, Update, Delete
- ✅ **Real-time Features** - Live time counter
- ✅ **User Roles** - Employee vs Admin access
- ✅ **Business Logic** - Time calculations, scheduling
- ✅ **UI/UX Design** - Modern, responsive interface

---

## 📝 Summary

You now have a complete employee management system with:

✅ **Time Tracking** - Clock in/out, breaks, automatic calculations  
✅ **Scheduling** - Create and manage employee shifts  
✅ **Time Off** - Request and approve vacation/sick leave  
✅ **Dashboards** - Beautiful, functional interfaces  
✅ **Security** - Password protection, session management  
✅ **Mobile-Ready** - Works on all devices  

**Ready to use!** Just integrate into app.py and run the setup script.

---

## 🆘 Need Help?

Check the code comments in:
- `employee_system.py` - Backend logic
- `employee_routes.py` - Flask routes
- `templates/employee/` - HTML templates

All functions are well-documented!
