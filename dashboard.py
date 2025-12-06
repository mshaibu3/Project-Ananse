from flask import Flask, render_template, send_from_directory
import sqlite3
import os

app = Flask(__name__)
DB_PATH = "evidence_locker.db" # Pointing to the DB created by your main app

def get_violations():
    """Fetch all speeding tickets from the database"""
    # We use a try-catch in case the DB is locked by the main app
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        # We join the table to get the data (Assuming simple schema from setup)
        # If schema varies, we just select *
        cur.execute("SELECT * FROM violations ORDER BY id DESC")
        rows = cur.fetchall()
        conn.close()
        return rows
    except Exception as e:
        print(f"DB Error: {e}")
        return []

@app.route('/')
def index():
    tickets = get_violations()
    # Calculate stats
    total_fines = len(tickets) * 250 # GHS 250 per fine
    return render_template('index.html', tickets=tickets, total=total_fines)

@app.route('/evidence/<path:filename>')
def serve_image(filename):
    # This lets the browser load the images saved in your folder
    return send_from_directory('.', filename)

if __name__ == '__main__':
    print("--- POLICE COMMAND CENTER ACTIVE ---")
    print("Open your browser to: http://127.0.0.1:5000")
    app.run(debug=True, port=5000)