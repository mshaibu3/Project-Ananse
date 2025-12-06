import sqlite3
import os

# Ensure we look for the DB in the current folder
db_file = "evidence_locker.db"

print(f"--- DATABASE REPAIR TOOL (V2) ---")
print(f"Target Database: {os.path.abspath(db_file)}")

conn = sqlite3.connect(db_file)
cursor = conn.cursor()

# 1. Force Create the Table
print("1. Creating table 'violations'...")
cursor.execute("""
    CREATE TABLE IF NOT EXISTS violations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT,
        plate_hash TEXT,
        vehicle_type TEXT,
        speed REAL,
        encrypted_data BLOB,
        synced INTEGER DEFAULT 0
    )
""")

# 2. Check if it's empty
cursor.execute("SELECT count(*) FROM violations")
count = cursor.fetchone()[0]
print(f"   > Current row count: {count}")

# 3. Add a Test Record if empty
if count == 0:
    print("2. Inserting TEST VIOLATION to fix dashboard...")
    
    # FIX: We use '?' placeholders and pass the data as a tuple at the end.
    # This is the safe way to handle binary (BLOB) data in SQLite.
    cursor.execute("""
        INSERT INTO violations (timestamp, plate_hash, vehicle_type, speed, encrypted_data)
        VALUES (datetime('now'), ?, ?, ?, ?)
    """, ('GR-TEST-FIX', 'car', 125.0, b'fake_encrypted_data'))
    
    conn.commit()
    print("   > Test record added.")
else:
    print("2. Table exists and has data. No changes needed.")

conn.close()
print("\n[SUCCESS] Database is fixed.")
print("Now restart dashboard.py")