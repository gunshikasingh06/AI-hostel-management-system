from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from ai_engine import run_allocation

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect('hostel.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS rooms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            room_number TEXT NOT NULL,
            capacity INTEGER NOT NULL,
            room_type TEXT NOT NULL,
            current_occupancy INTEGER DEFAULT 0
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            gender TEXT NOT NULL,
            branch TEXT NOT NULL,
            sleep_habit TEXT NOT NULL,
            assigned_room_id INTEGER,
            FOREIGN KEY (assigned_room_id) REFERENCES rooms(id)
        )
    ''')
    cursor.execute("SELECT COUNT(*) FROM rooms")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO rooms (room_number, capacity, room_type, current_occupancy) VALUES ('101', 2, 'AC', 0)")
        cursor.execute("INSERT INTO rooms (room_number, capacity, room_type, current_occupancy) VALUES ('102', 2, 'Non-AC', 0)")
        cursor.execute("INSERT INTO rooms (room_number, capacity, room_type, current_occupancy) VALUES ('103', 2, 'AC', 0)")
    conn.commit()
    conn.close()

def get_db_connection():
    conn = sqlite3.connect('hostel.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        gender = request.form['gender']
        branch = request.form['branch']
        sleep_habit = request.form['sleep_habit']
        
        conn = get_db_connection()
        conn.execute(
            "INSERT INTO students (name, gender, branch, sleep_habit) VALUES (?, ?, ?, ?)",
            (name, gender, branch, sleep_habit)
        )
        conn.commit()
        conn.close()
        return redirect(url_for('admin'))
        
    return render_template('register.html')

@app.route('/admin')
def admin():
    conn = get_db_connection()
    students = conn.execute(
        "SELECT students.*, rooms.room_number FROM students LEFT JOIN rooms ON students.assigned_room_id = rooms.id"
    ).fetchall()
    conn.close()
    return render_template('admin.html', students=students)

@app.route('/allocate', methods=['POST'])
def allocate():
    run_allocation()
    return redirect(url_for('admin'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)