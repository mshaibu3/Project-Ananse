import os

# Define the folder name
PROJECT_NAME = "project_ananse"

# Define the file contents
files = {
    f"{PROJECT_NAME}/requirements.txt": """opencv-python-headless
ultralytics
easyocr
pyserial
cryptography
python-dotenv
requests
numpy
""",

    f"{PROJECT_NAME}/.env.example": """# --- HARDWARE CONFIG ---
LIDAR_PORT=/dev/ttyS0
CAMERA_INDEX=0
DEVICE_ID=ANANSE_ACCRA_001

# --- TRAFFIC RULES ---
# 80 km/h for cars, 60 km/h for trucks
SPEED_LIMIT_CAR=80.0
SPEED_LIMIT_TRUCK=60.0
FINE_AMOUNT_GHS=250.00

# --- SECURITY ---
# Run python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
ENCRYPTION_KEY=

# --- API KEYS (MOCK) ---
HUBTEL_CLIENT_ID=gh_abc123
HUBTEL_CLIENT_SECRET=sh_xyz789
MTN_MOMO_PRIMARY_KEY=momo_pk_123
MTN_MOMO_USER_ID=momo_user_456
""",

    f"{PROJECT_NAME}/src/__init__.py": "",

    f"{PROJECT_NAME}/src/config.py": """import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Hardware
    LIDAR_PORT = os.getenv("LIDAR_PORT", "/dev/ttyS0")
    BAUD_RATE = 115200
    CAMERA_INDEX = int(os.getenv("CAMERA_INDEX", 0))
    DEVICE_ID = os.getenv("DEVICE_ID", "ANANSE_DEV_UNIT")

    # Rules
    LIMITS = {
        "car": float(os.getenv("SPEED_LIMIT_CAR", 80.0)),
        "truck": float(os.getenv("SPEED_LIMIT_TRUCK", 60.0)),
        "bus": float(os.getenv("SPEED_LIMIT_TRUCK", 60.0)),
        "motorcycle": float(os.getenv("SPEED_LIMIT_CAR", 80.0))
    }
    FINE_AMOUNT = float(os.getenv("FINE_AMOUNT_GHS", 250.0))

    # Security
    KEY = os.getenv("ENCRYPTION_KEY").encode() if os.getenv("ENCRYPTION_KEY") else None

    # Services
    API_HUBTEL = {"id": os.getenv("HUBTEL_CLIENT_ID"), "secret": os.getenv("HUBTEL_CLIENT_SECRET")}
    API_MOMO = {"key": os.getenv("MTN_MOMO_PRIMARY_KEY"), "user": os.getenv("MTN_MOMO_USER_ID")}
""",

    f"{PROJECT_NAME}/src/database.py": """import sqlite3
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
            conn.execute(\"\"\"
                CREATE TABLE IF NOT EXISTS violations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT,
                    plate_hash TEXT,
                    vehicle_type TEXT,
                    speed REAL,
                    encrypted_data BLOB,
                    synced INTEGER DEFAULT 0
                )
            \"\"\")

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
            conn.execute(\"\"\"
                INSERT INTO violations (timestamp, plate_hash, vehicle_type, speed, encrypted_data)
                VALUES (?, ?, ?, ?, ?)
            \"\"\", (datetime.now().isoformat(), plate_hash, v_type, speed, encrypted_img + b":::" + encrypted_meta))
        
        # 5. Clean up raw file
        if os.path.exists(image_path):
            os.remove(image_path)
            
        print(f"[VAULT] Violation secured. Ref: {plate_hash[:8]}")
""",

    f"{PROJECT_NAME}/src/hardware.py": """import serial
import time
import cv2
import multiprocessing

class LidarProcess(multiprocessing.Process):
    def __init__(self, port, baud, shared_speed_val):
        super().__init__()
        self.port = port
        self.baud = baud
        self.speed_val = shared_speed_val
        self.running = True

    def run(self):
        try:
            ser = serial.Serial(self.port, self.baud, timeout=0.1)
            last_dist = 0
            last_time = time.time()
            
            while self.running:
                # TF-LiDAR Protocol: 0x59 0x59 [DistL] [DistH] ...
                if ser.in_waiting > 8:
                    if ser.read() == b'\\x59' and ser.read() == b'\\x59':
                        data = ser.read(7)
                        dist = data[0] + data[1] * 256 # Distance in cm
                        
                        now = time.time()
                        dt = now - last_time
                        
                        if dt > 0:
                            # Calculate Speed (cm/s to km/h)
                            # Simple Low-Pass Filter (Smoothing)
                            raw_speed = (abs(dist - last_dist) / dt) * 0.036
                            filtered_speed = (raw_speed * 0.6) + (self.speed_val.value * 0.4)
                            
                            self.speed_val.value = filtered_speed
                            
                            last_dist = dist
                            last_time = now
        except Exception as e:
            # Silent fail for simulation if hardware missing
            pass

class Camera:
    def __init__(self, index=0):
        self.cap = cv2.VideoCapture(index)
        self.cap.set(3, 1920) # Width
        self.cap.set(4, 1080) # Height

    def take_photo(self):
        ret, frame = self.cap.read()
        if ret:
            fname = f"evidence_{int(time.time())}.jpg"
            cv2.imwrite(fname, frame)
            return fname, frame
        return None, None

    def release(self):
        self.cap.release()
""",

    f"{PROJECT_NAME}/src/ghana_services.py": """import time
import random

class GhanaServices:
    @staticmethod
    def dvla_lookup(plate):
        print(f"[API] Querying DVLA for {plate}...")
        time.sleep(0.5) # Simulate network lag
        
        # Mocking valid plates
        if "GR" in plate or "AS" in plate:
            return {
                "status": "found",
                "owner": "Kwame Mensah",
                "phone": "+233540000000",
                "make": "Toyota Hiace",
                "insurance_expiry": "2026-12-01"
            }
        return {"status": "not_found"}

    @staticmethod
    def send_sms_hubtel(phone, message):
        print(f"[SMS] Sending via HUBTEL to {phone}: '{message}'")
        return True

    @staticmethod
    def charge_momo_mtn(phone, amount, ref):
        print(f"[MOMO] Initiating Debit: GHS {amount} from {phone} (Ref: {ref})")
        time.sleep(1)
        
        # 90% Success Rate Simulation
        if random.random() > 0.1:
            print("[MOMO] Transaction Successful. Wallet Deducted.")
            return True
        else:
            print("[MOMO] Insufficient Funds. Lien placed on vehicle.")
            return False
""",

    f"{PROJECT_NAME}/src/ai_engine.py": """from ultralytics import YOLO
import easyocr
import re
import os

class AIEngine:
    def __init__(self):
        print("[AI] Loading YOLOv8 Nano (Vehicle Detection)...")
        # Downloads model if not present
        self.yolo = YOLO("yolov8n.pt") 
        print("[AI] Loading EasyOCR (Plate Reading)...")
        self.reader = easyocr.Reader(['en'], gpu=False)

    def analyze_vehicle_type(self, image_path):
        results = self.yolo(image_path, verbose=False)
        detected_cls = "car" # Default
        
        max_area = 0
        for box in results[0].boxes:
            cls_name = self.yolo.names[int(box.cls[0])]
            if cls_name in ['car', 'truck', 'bus', 'motorcycle']:
                area = box.xywh[0][2] * box.xywh[0][3]
                if area > max_area:
                    max_area = area
                    detected_cls = cls_name
        return detected_cls

    def read_ghana_plate(self, frame):
        results = self.reader.readtext(frame, detail=0)
        
        # Regex for Ghana Plates
        ghana_plate_pattern = re.compile(r'[A-Z]{2}[-\s]?[0-9]{1,4}[-\s]?[0-9]{2}')
        
        for text in results:
            clean_text = text.upper().replace(".", "")
            if ghana_plate_pattern.search(clean_text):
                return clean_text.replace(" ", "-")
        
        return None
""",

    f"{PROJECT_NAME}/main.py": """import time
import multiprocessing
from src.config import Config
from src.hardware import LidarProcess, Camera
from src.ai_engine import AIEngine
from src.database import SecureVault
from src.ghana_services import GhanaServices

def main():
    print("--- PROJECT ANANSE: GHOST COP SYSTEM STARTING ---")
    
    # 1. Start Hardware
    shared_speed = multiprocessing.Value('d', 0.0)
    lidar = LidarProcess(Config.LIDAR_PORT, Config.BAUD_RATE, shared_speed)
    lidar.start()
    
    cam = Camera(Config.CAMERA_INDEX)
    
    # 2. Init Logic Modules
    ai = AIEngine()
    vault = SecureVault()
    
    print("[SYSTEM] ARMED AND READY.")
    
    try:
        while True:
            # Read Live Speed
            current_speed = shared_speed.value
            
            # Use keyboard input for testing if no sensors
            # current_speed = float(input("Enter simulated speed: ")) 
            
            if current_speed > 50:
                print(f"\\r[RADAR] Target: {current_speed:.1f} km/h", end="")
                
                if current_speed > Config.LIMITS['car']: 
                    print(f"\\n[TRIGGER] Potential Violation detected @ {current_speed:.1f} km/h")
                    
                    img_path, frame = cam.take_photo()
                    
                    if img_path:
                        v_type = ai.analyze_vehicle_type(img_path)
                        limit = Config.LIMITS.get(v_type, 80.0)
                        
                        print(f"[AI] Vehicle: {v_type.upper()} | Limit: {limit} km/h")
                        
                        if current_speed > limit:
                            plate = ai.read_ghana_plate(frame)
                            
                            if plate:
                                print(f"[ANPR] Plate Identified: {plate}")
                                owner_data = GhanaServices.dvla_lookup(plate)
                                
                                if owner_data['status'] == 'found':
                                    msg = f"Violation: {v_type} Speeding ({int(current_speed)}km/h). Fine: GHS {Config.FINE_AMOUNT}."
                                    GhanaServices.send_sms_hubtel(owner_data['phone'], msg)
                                    GhanaServices.charge_momo_mtn(owner_data['phone'], Config.FINE_AMOUNT, plate)
                                    
                                    vault.store_violation(plate, current_speed, v_type, img_path, owner_data)
                                else:
                                    print("[ERROR] Fake Plate or Unregistered Vehicle.")
                            else:
                                print("[ANPR] Could not read plate.")
                        else:
                            print("[JUDGE] False Alarm. Speed is safe for this vehicle type.")
                    
                    time.sleep(3)
                    
            time.sleep(0.05)
            
    except KeyboardInterrupt:
        print("\\n[SYSTEM] Shutting down...")
        lidar.terminate()
        cam.release()

if __name__ == "__main__":
    main()
"""
}

def create_project():
    # Create Root Directory
    if not os.path.exists(PROJECT_NAME):
        os.makedirs(PROJECT_NAME)
        print(f"Created directory: {PROJECT_NAME}")
    
    # Create Src Directory
    src_dir = os.path.join(PROJECT_NAME, "src")
    if not os.path.exists(src_dir):
        os.makedirs(src_dir)

    # Write Files
    for filepath, content in files.items():
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"Generated: {filepath}")

    print("\\n[SUCCESS] Project Ananse folder created!")
    print(f"1. cd {PROJECT_NAME}")
    print("2. pip install -r requirements.txt")
    print("3. cp .env.example .env")
    print("4. python main.py")

if __name__ == "__main__":
    create_project()