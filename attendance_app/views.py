from django.shortcuts import render , redirect
import MySQLdb
from attendance_app import attendance_functions
from datetime import datetime , timedelta

# Create your views here.

current_time = datetime.now().replace(microsecond=0)

db = MySQLdb.connect(
    host='localhost',
    user='root',
    password='root',
    database='employee_management'
)
c = db.cursor()

def home(request):
    return render(request, 'home.html')

def admin(request):
    return render(request, 'admin.html')

def login(request):
    if request.method == 'POST':
        username = request.POST.get('email')
        password = request.POST.get('password')
        
        c.execute("SELECT * FROM login WHERE email = %s AND password = %s", (username, password))
        admin = c.fetchone()
        
        if admin:
            return redirect('adminlogin')
        else:
            return render(request, 'login.html', {'error': 'Invalid username or password'})
    return render(request, 'login.html')


def attendance(request):
    c.execute("SELECT EmployeeID,Name FROM employees")
    employees = [{"id": row[0], "name": row[1]} for row in c.fetchall()]
    if request.method == 'POST':
        recognized_name = attendance_functions.face_attendance()
        employee_name = request.POST.get('employee_name_text')
        if recognized_name == employee_name:       
            employee_id = request.POST.get('employee_name')
            work_mode = request.POST.get('work_mode')
            attendance_status = "Present"
            date = current_time.date()
            if work_mode == "WFH":
                check_in_time = None
                check_out_time = None
            else:
                check_in_time = current_time.time()
                check_out_time = (current_time + timedelta(hours=9)).time()
            check_query = """
            SELECT 1 FROM attendance
            WHERE EmployeeID = %s AND Date = %s
            """
            c.execute(check_query, (employee_id, date))
            already_marked = c.fetchone()
            
            if already_marked:
                return render(request, 'attendance.html', {'message': 'Attendance already marked for today!',' employees': employees})
            else:    
                print(employee_name,employee_id, date, check_in_time, check_out_time, attendance_status, work_mode)
                qry = "insert into attendance (EmployeeID, Date, CheckIn, CheckOut, AttendanceStatus, WorkMode) values (%s, %s, %s, %s, %s, %s)" 
                c.execute(qry,(employee_id, date, check_in_time, check_out_time, attendance_status, work_mode))
                db.commit()
                return render(request, 'attendance.html', {'message': 'Attendance marked successfully!',' employees': employees})
        else:
            return render(request, 'attendance.html', {'message': 'Face not recognized. Attendance not marked.', 'employees': employees})
    return render(request, 'attendance.html', {'employees': employees})

def productivity(request):
    c.execute("SELECT EmployeeID,Name FROM employees")
    employees = [{"id": row[0], "name": row[1]} for row in c.fetchall()]
    if request.method == 'POST':
        employee_id = request.POST.get('employee_name')
        task_assigned = request.POST.get('task_assigned')
        task_completed = request.POST.get('task_completed')
        date = current_time.date()
        hours_worked = request.POST.get('hours_worked')
        check_qry = "select 1 from productivity where EmployeeID=%s and Date=%s"
        c.execute(check_qry,(employee_id, date))
        already_exists = c.fetchone()
        if already_exists:
            return render(request, 'productivity.html', {'message': 'Productivity data already recorded for today!', 'employees' : employees,'date':current_time.date()})
        else:
            qry = "insert into productivity (EmployeeID, Date, TasksAssigned, TasksCompleted, HoursWorked) values (%s, %s, %s, %s, %s)" 
            c.execute(qry,(employee_id, date, task_assigned, task_completed, hours_worked))
            db.commit()
            return render(request, 'productivity.html', {'message': 'Productivity data recorded successfully!', 'employees': employees,'date':current_time.date()})
    return render(request, 'productivity.html', {'employees': employees,'date':current_time.date()})

def register(request):
    if request.method == 'POST':
        name = request.POST.get('name').capitalize()
        department = request.POST.get('department')
        role = request.POST.get('role')
        joining_date = request.POST.get('joining_date')
        shift_start = '09:30:00'
        shift_end = '18:30:00'
        image = request.FILES.get('image')
        image_path = f"attendance_app/register_images/{name}.jpg"
        check_qry  = "select 1 from employees where Name=%s"
        c.execute(check_qry,(name,))
        already_exists = c.fetchone()
        if already_exists:
            return render(request, 'register.html', {'message': 'Employee with this name already exists!'})
        else:    
            with open(image_path, 'wb+') as destination:
                for chunk in image.chunks():
                    destination.write(chunk)
            insert_query = "INSERT INTO employees (Name, Department, Role, JoiningDate, ShiftStart, ShiftEnd) VALUES (%s, %s, %s, %s, %s, %s)"
            c.execute(insert_query, (name, department, role, joining_date, shift_start, shift_end))
            db.commit()
            attendance_functions.register_faces()
            return render(request, 'register.html', {'message': 'Employee registered successfully!'})
         

    return render(request, 'register.html')

def leave(request):
    c.execute("SELECT EmployeeID,Name FROM employees")
    employees = [{"id": row[0], "name": row[1]} for row in c.fetchall()]
    # employeeid = [emp for emp in employees]
    # check_qry = "select 1 from attendance where EmployeeID=%s and Date=%s"
    # empid=[]
    # for i in range(len(employeeid)):
    #     c.execute(check_qry,(employeeid[i],current_time.date()))
    #     already_marked = c.fetchone()
    #     if not already_marked:
    #         empid.append(employeeid[i])
    # not_marked_emp=[]
    # for j in range(len(empid)):
    #     qry="SELECT EmployeeID,Name FROM Employees WHERE EmployeeID=%s"
    #     c.execute(qry,(empid[j],))
    #     not_marked_emp.append([{"id": row[0], "name": row[1]} for row in c.fetchall()])

    if request.method == 'POST':
        employee_id = request.POST.get('employee_name')
        leave_type = request.POST.get('leave_type')
        date = current_time.date()
        check_qry = "select 1 from attendance where EmployeeID=%s and Date=%s"
        c.execute(check_qry,(employee_id, date))
        already_marked = c.fetchone()
        if already_marked:
            return render(request, 'leave.html', {'message': 'Attendance already marked for today!'})
        else:    
            qry = "insert into attendance (EmployeeID, Date, CheckIn, CheckOut, AttendanceStatus, WorkMode) values (%s, %s, %s, %s, %s, %s)" 
            c.execute(qry,(employee_id, date, None, None, leave_type, leave_type))
            db.commit()
            return render(request, 'leave.html', {'message': 'Leave marked successfully!'})
    return render(request, 'leave.html', {'employees': employees})
