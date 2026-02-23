from flask import Flask, render_template, request, redirect, session, url_for, flash
import mysql.connector
from config import DB_CONFIG 
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = 'VERY_SECRET_KEY'  # Change this!

# Helper: Get DB connection
def get_db():
    return mysql.connector.connect(**DB_CONFIG)

@app.route('/')
def index():
    return render_template('index.html')

# Registration
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = generate_password_hash(request.form['password'])
        role = request.form['role']
        conn = get_db()
        cur = conn.cursor()
        try:
            cur.execute("INSERT INTO users (username, password, role) VALUES (%s, %s, %s)", (username, password, role))
            conn.commit()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except mysql.connector.errors.IntegrityError:
            flash('Username already exists.', 'danger')
        finally:
            cur.close(), conn.close()
    return render_template('register.html')

# Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_db()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM users WHERE username=%s", (username,))
        user = cur.fetchone()
        cur.close(), conn.close()
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['role'] = user['role']
            flash('Login successful.', 'success')
            if user['role'] == 'admin':
                return redirect(url_for('admin_dashboard'))
            return redirect(url_for('user_dashboard'))
        flash('Invalid credentials.', 'danger')
    return render_template('login.html')

# Logout
@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out.', 'success')
    return redirect(url_for('index'))

# Admin Dashboard
@app.route('/admin')
def admin_dashboard():
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT s.*, u.username as booked_by
        FROM slots s
        LEFT JOIN bookings b ON s.id = b.slot_id
        LEFT JOIN users u ON b.user_id = u.id
        ORDER BY s.slot_time
    """)
    slots = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('admin_dashboard.html', slots=slots)


# Create Slot (Admin)
@app.route('/admin/create_slot', methods=['POST'])
def create_slot():
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    title = request.form['title']
    slot_time = request.form['slot_time']
    conn = get_db()
    cur = conn.cursor()
    cur.execute("INSERT INTO slots (title, slot_time) VALUES (%s, %s)", (title, slot_time))
    conn.commit()
    cur.close()
    conn.close()
    flash('Slot created.', 'success')
    return redirect(url_for('admin_dashboard'))


# Delete Slot (Admin)
@app.route('/admin/delete_slot/<int:slot_id>')
def delete_slot(slot_id):
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM slots WHERE id=%s", (slot_id,))
    conn.commit()
    cur.close(), conn.close()
    flash('Slot deleted.', 'danger')
    return redirect(url_for('admin_dashboard'))

# User Dashboard
@app.route('/dashboard')
def user_dashboard():
    if session.get('role') != 'user':
        return redirect(url_for('login'))
    user_id = session['user_id']
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT s.id, s.title, s.slot_time, s.is_booked,
            b.id as booking_id, u.username as booked_by
        FROM slots s
        LEFT JOIN bookings b ON s.id = b.slot_id
        LEFT JOIN users u ON b.user_id = u.id
        ORDER BY s.slot_time
    """)
    slots = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('user_dashboard.html', slots=slots, user_id=user_id)



# Book Slot
@app.route('/book/<int:slot_id>', methods=['POST'])
def book_slot(slot_id):
    if session.get('role') != 'user':
        return redirect(url_for('login'))
    user_id = session['user_id']
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT is_booked FROM slots WHERE id=%s", (slot_id,))
    slot = cur.fetchone()
    if not slot or slot['is_booked']:
        cur.close(), conn.close()
        flash('Slot already booked!', 'danger')
        return redirect(url_for('user_dashboard'))
    # Check if user has already booked this slot
    cur.execute("SELECT * FROM bookings WHERE user_id=%s AND slot_id=%s", (user_id, slot_id))
    if cur.fetchone():
        cur.close(), conn.close()
        flash('You have already booked this slot!', 'warning')
        return redirect(url_for('user_dashboard'))
    # Book it
    cur.execute("INSERT INTO bookings (user_id, slot_id) VALUES (%s, %s)", (user_id, slot_id))
    cur.execute("UPDATE slots SET is_booked=TRUE WHERE id=%s", (slot_id,))
    conn.commit()
    cur.close(), conn.close()
    flash('Booking successful!', 'success')
    return redirect(url_for('user_dashboard'))


@app.route('/admin/create_slots_bulk', methods=['POST'])
def create_slots_bulk():
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    title = request.form['title']
    start_time = request.form['start_time']
    num_hours = int(request.form['num_hours'])
    start_dt = datetime.strptime(start_time, '%Y-%m-%dT%H:%M')
    conn = get_db()
    cur = conn.cursor()
    for i in range(num_hours):
        slot_time = start_dt + timedelta(hours=i)
        cur.execute("INSERT INTO slots (title, slot_time) VALUES (%s, %s)", (title, slot_time.strftime('%Y-%m-%d %H:%M:%S')))
    conn.commit()
    cur.close()
    conn.close()
    flash(f'{num_hours} slots created!', 'success')
    return redirect(url_for('admin_dashboard'))

if __name__ == "__main__":
    app.run(debug=True)