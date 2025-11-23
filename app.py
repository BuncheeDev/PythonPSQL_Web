from flask import Flask, render_template, request, redirect, url_for, flash
import psycopg2
from psycopg2.extras import RealDictCursor

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'

# Database Configuration
DB_CONFIG = {
    'host': '192.168.2.128',
    'database': 'student_db',
    'user': 'test',
    'password': 'password'
}

# ============================================
# Database Connection Helper
# ============================================
def get_db_connection():
    """Create and return a database connection"""
    conn = psycopg2.connect(**DB_CONFIG)
    return conn

# ============================================
# Database Initialization
# ============================================
def init_database():
    """Initialize database with schema and sample data"""
    try:
        conn = get_db_connection()
        cur = conn.cursor()

        # Read and execute schema.sql
        with open('schema.sql', 'r', encoding='utf-8') as f:
            schema_sql = f.read()
            cur.execute(schema_sql)

        conn.commit()
        cur.close()
        conn.close()
        print("Database initialized successfully!")
    except Exception as e:
        print(f"Error initializing database: {e}")

# ============================================
# Routes
# ============================================

@app.route('/')
def index():
    """Home page - Display all students with their enrollments"""
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)

    # Get all students
    cur.execute('SELECT * FROM students ORDER BY student_code')
    students = cur.fetchall()

    # Get enrollment statistics
    cur.execute('''
        SELECT
            s.student_id,
            s.student_code,
            s.first_name,
            s.last_name,
            COUNT(r.registration_id) as course_count
        FROM students s
        LEFT JOIN registrations r ON s.student_id = r.student_id
        GROUP BY s.student_id, s.student_code, s.first_name, s.last_name
        ORDER BY s.student_code
    ''')
    student_stats = cur.fetchall()

    cur.close()
    conn.close()

    return render_template('index.html', students=student_stats)

@app.route('/student/<int:student_id>')
def student_detail(student_id):
    """Show student details and their course registrations"""
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)

    # Get student info
    cur.execute('SELECT * FROM students WHERE student_id = %s', (student_id,))
    student = cur.fetchone()

    if not student:
        flash('ไม่พบข้อมูลนักศึกษา', 'error')
        return redirect(url_for('index'))

    # Get student's registrations
    cur.execute('''
        SELECT
            r.registration_id,
            c.course_code,
            c.course_name,
            c.credits,
            r.semester,
            r.year,
            r.grade
        FROM registrations r
        JOIN courses c ON r.course_id = c.course_id
        WHERE r.student_id = %s
        ORDER BY r.year DESC, r.semester DESC, c.course_code
    ''', (student_id,))
    registrations = cur.fetchall()

    cur.close()
    conn.close()

    return render_template('student_detail.html', student=student, registrations=registrations)

@app.route('/students')
def students_list():
    """List all students"""
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)

    cur.execute('SELECT * FROM students ORDER BY student_code')
    students = cur.fetchall()

    cur.close()
    conn.close()

    return render_template('students.html', students=students)

@app.route('/student/add', methods=['GET', 'POST'])
def add_student():
    """Add a new student"""
    if request.method == 'POST':
        student_code = request.form['student_code']
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        email = request.form['email']
        phone = request.form.get('phone', '')

        try:
            conn = get_db_connection()
            cur = conn.cursor()

            cur.execute('''
                INSERT INTO students (student_code, first_name, last_name, email, phone)
                VALUES (%s, %s, %s, %s, %s)
            ''', (student_code, first_name, last_name, email, phone))

            conn.commit()
            cur.close()
            conn.close()

            flash('เพิ่มข้อมูลนักศึกษาสำเร็จ', 'success')
            return redirect(url_for('students_list'))
        except Exception as e:
            flash(f'@4I-4%2: {str(e)}', 'error')

    return render_template('add_student.html')

@app.route('/student/edit/<int:student_id>', methods=['GET', 'POST'])
def edit_student(student_id):
    """Edit student information"""
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)

    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        email = request.form['email']
        phone = request.form.get('phone', '')

        try:
            cur.execute('''
                UPDATE students
                SET first_name = %s, last_name = %s, email = %s, phone = %s
                WHERE student_id = %s
            ''', (first_name, last_name, email, phone, student_id))

            conn.commit()
            cur.close()
            conn.close()

            flash('AIDI-!9%1(6)2*3@#G', 'success')
            return redirect(url_for('student_detail', student_id=student_id))
        except Exception as e:
            flash(f'@4I-4%2: {str(e)}', 'error')

    cur.execute('SELECT * FROM students WHERE student_id = %s', (student_id,))
    student = cur.fetchone()

    cur.close()
    conn.close()

    if not student:
        flash('ไม่พบข้อมูลนักศึกษา', 'error')
        return redirect(url_for('students_list'))

    return render_template('edit_student.html', student=student)

@app.route('/student/delete/<int:student_id>', methods=['POST'])
def delete_student(student_id):
    """Delete a student"""
    try:
        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute('DELETE FROM students WHERE student_id = %s', (student_id,))

        conn.commit()
        cur.close()
        conn.close()

        flash('%I-!9%1(6)2*3@#G', 'success')
    except Exception as e:
        flash(f'@4I-4%2: {str(e)}', 'error')

    return redirect(url_for('students_list'))

@app.route('/courses')
def courses_list():
    """List all courses with enrollment count"""
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)

    cur.execute('''
        SELECT
            c.*,
            COUNT(r.registration_id) as enrolled_count
        FROM courses c
        LEFT JOIN registrations r ON c.course_id = r.course_id
        GROUP BY c.course_id
        ORDER BY c.course_code
    ''')
    courses = cur.fetchall()

    cur.close()
    conn.close()

    return render_template('courses.html', courses=courses)

@app.route('/registrations')
def registrations_list():
    """List all registrations"""
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)

    cur.execute('''
        SELECT
            r.registration_id,
            s.student_code,
            s.first_name,
            s.last_name,
            c.course_code,
            c.course_name,
            c.credits,
            r.semester,
            r.year,
            r.grade
        FROM registrations r
        JOIN students s ON r.student_id = s.student_id
        JOIN courses c ON r.course_id = c.course_id
        ORDER BY s.student_code, c.course_code
    ''')
    registrations = cur.fetchall()

    cur.close()
    conn.close()

    return render_template('registrations.html', registrations=registrations)

@app.route('/registration/add/<int:student_id>', methods=['GET', 'POST'])
def add_registration(student_id):
    """Add a course registration for a student"""
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)

    if request.method == 'POST':
        course_id = request.form['course_id']
        semester = request.form['semester']
        year = request.form['year']

        try:
            cur.execute('''
                INSERT INTO registrations (student_id, course_id, semester, year)
                VALUES (%s, %s, %s, %s)
            ''', (student_id, course_id, semester, year))

            conn.commit()
            flash('ลงทะเบียนวิชาสำเร็จ', 'success')
            return redirect(url_for('student_detail', student_id=student_id))
        except Exception as e:
            flash(f'@4I-4%2: {str(e)}', 'error')

    # Get student info
    cur.execute('SELECT * FROM students WHERE student_id = %s', (student_id,))
    student = cur.fetchone()

    # Get available courses
    cur.execute('SELECT * FROM courses ORDER BY course_code')
    courses = cur.fetchall()

    cur.close()
    conn.close()

    return render_template('add_registration.html', student=student, courses=courses)

@app.route('/registration/delete/<int:registration_id>', methods=['POST'])
def delete_registration(registration_id):
    """Delete a registration"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)

        # Get student_id before deleting
        cur.execute('SELECT student_id FROM registrations WHERE registration_id = %s', (registration_id,))
        result = cur.fetchone()
        student_id = result['student_id'] if result else None

        cur.execute('DELETE FROM registrations WHERE registration_id = %s', (registration_id,))

        conn.commit()
        cur.close()
        conn.close()

        flash('"@%42#%0@5"*3@#G', 'success')

        if student_id:
            return redirect(url_for('student_detail', student_id=student_id))
    except Exception as e:
        flash(f'@4I-4%2: {str(e)}', 'error')

    return redirect(url_for('registrations_list'))

# ============================================
# Main
# ============================================
if __name__ == '__main__':
    # Initialize database on first run
    try:
        init_database()
    except Exception as e:
        print(f"Note: {e}")

    app.run(debug=True, host='0.0.0.0', port=5000)
