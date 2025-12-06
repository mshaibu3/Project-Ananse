import sqlite3
import hashlib
import os
from datetime import datetime
from cryptography.fernet import Fernet
from src.config import Config

class SecureVault:
    def __init__(self, db_path="evidence_locker.db"):
        self.db_path = db_path
        self.cipher = Fernet(Config.KEY) if Config.KEY else None
        self.init_db()

    def init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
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

    def store_violation(self, plate, speed, v_type, image_path, owner_info):
        if not self.cipher:
            print("[ERROR] No Encryption Key found in .env. Cannot secure evidence.")
            return

        # 1. Read Image
        with open(image_path, "rb") as f:
            img_bytes = f.read()

        # 2. Prepare Sensitive Payload
        payload = f"{plate}|{owner_info['name']}|{owner_info['phone']}".encode()
        
        # 3. Encrypt Everything (Image + Metadata)
        encrypted_img = self.cipher.encrypt(img_bytes)
        encrypted_meta = self.cipher.encrypt(payload)

        # 4. Save to DB
        plate_hash = hashlib.sha256(plate.encode()).hexdigest()
        
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT INTO violations (timestamp, plate_hash, vehicle_type, speed, encrypted_data)
                VALUES (?, ?, ?, ?, ?)
            """, (datetime.now().isoformat(), plate_hash, v_type, speed, encrypted_img + b":::" + encrypted_meta))
        
        # 5. Clean up raw file
        if os.path.exists(image_path):
            os.remove(image_path)
            
        print(f"[VAULT] Violation secured. Ref: {plate_hash[:8]}")
