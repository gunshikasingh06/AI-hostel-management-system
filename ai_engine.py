import sqlite3

def run_allocation():
    conn = sqlite3.connect('hostel.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM students WHERE assigned_room_id IS NULL")
    students = cursor.fetchall()
    
    cursor.execute("SELECT * FROM rooms")
    rooms = cursor.fetchall()
    
    for student in students:
        for room in rooms:
            if room['current_occupancy'] < room['capacity']:
                cursor.execute(
                    "UPDATE students SET assigned_room_id = ? WHERE id = ?",
                    (room['id'], student['id'])
                )
                cursor.execute(
                    "UPDATE rooms SET current_occupancy = current_occupancy + 1 WHERE id = ?",
                    (room['id'],)
                )
                conn.commit()
                room = dict(room)
                room['current_occupancy'] += 1
                break
                
    conn.close()