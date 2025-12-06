import os

# 1. Create the SRC directory if it doesn't exist
if not os.path.exists("src"):
    os.makedirs("src")

# 2. Create requirements.txt
req_content = """opencv-python-headless
ultralytics
easyocr
pyserial
cryptography
python-dotenv
requests
numpy
"""
with open("requirements.txt", "w") as f:
    f.write(req_content)

# 3. Create .env config file
env_content = """LIDAR_PORT=COM3
CAMERA_INDEX=0
SPEED_LIMIT_CAR=80.0
SPEED_LIMIT_TRUCK=60.0
FINE_AMOUNT_GHS=250.00
"""
with open(".env", "w") as f:
    f.write(env_content)

# 4. Create empty __init__.py
with open("src/__init__.py", "w") as f:
    f.write("")

# 5. Create src/config.py
config_content = """import os
from dotenv import load_dotenv
load_dotenv()
class Config:
    LIDAR_PORT = os.getenv("LIDAR_PORT", "COM3")
    BAUD_RATE = 115200
    CAMERA_INDEX = int(os.getenv("CAMERA_INDEX", 0))
    LIMITS = {"car": 80.0, "truck": 60.0, "bus": 60.0, "motorcycle": 80.0}
    FINE_AMOUNT = float(os.getenv("FINE_AMOUNT_GHS", 250.0))
    KEY = None 
"""
with open("src/config.py", "w") as f:
    f.write(config_content)

# 6. Create src/hardware.py
hw_content = """import time
import cv2
import multiprocessing
class LidarProcess(multiprocessing.Process):
    def __init__(self, port, baud, shared_speed_val):
        super().__init__()
        self.speed_val = shared_speed_val
        self.running = True
    def run(self):
        while self.running:
            time.sleep(0.1) # Simulate hardware
class Camera:
    def __init__(self, index=0):
        self.cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)
    def take_photo(self):
        ret, frame = self.cap.read()
        if ret:
            fname = f"evidence_{int(time.time())}.jpg"
            cv2.imwrite(fname, frame)
            return fname, frame
        return None, None
    def release(self):
        self.cap.release()
"""
with open("src/hardware.py", "w") as f:
    f.write(hw_content)

# 7. Create src/ghana_services.py
service_content = """class GhanaServices:
    @staticmethod
    def dvla_lookup(plate):
        return {"status": "found", "phone": "+233540000000"}
    @staticmethod
    def send_sms_hubtel(phone, msg):
        print(f"SMS sent to {phone}")
    @staticmethod
    def charge_momo_mtn(phone, amt, ref):
        print(f"Charged {amt} GHS")
"""
with open("src/ghana_services.py", "w") as f:
    f.write(service_content)

# 8. Create src/ai_engine.py
ai_content = """from ultralytics import YOLO
import easyocr
class AIEngine:
    def __init__(self):
        print("Loading AI Models...")
        self.yolo = YOLO("yolov8n.pt")
        self.reader = easyocr.Reader(['en'], gpu=False)
    def analyze_vehicle_type(self, img_path):
        return "car"
    def read_ghana_plate(self, frame):
        return "GR-1234-24"
"""
with open("src/ai_engine.py", "w") as f:
    f.write(ai_content)

# 9. Create src/database.py
db_content = """import sqlite3
class SecureVault:
    def __init__(self):
        pass
    def store_violation(self, plate, speed, v_type, img, owner):
        print("Violation Stored in Database.")
"""
with open("src/database.py", "w") as f:
    f.write(db_content)

# 10. Create main.py
main_content = """import time
import multiprocessing
from src.config import Config
from src.hardware import LidarProcess, Camera
from src.ai_engine import AIEngine
from src.database import SecureVault
from src.ghana_services import GhanaServices

if __name__ == "__main__":
    multiprocessing.freeze_support()
    print("System Starting...")
    
    # Init Hardware
    shared_speed = multiprocessing.Value('d', 0.0)
    lidar = LidarProcess(Config.LIDAR_PORT, Config.BAUD_RATE, shared_speed)
    lidar.start()
    cam = Camera(Config.CAMERA_INDEX)
    
    # Init AI
    try:
        ai = AIEngine()
        print("System Ready. Press CTRL+C to stop.")
        while True:
            time.sleep(1)
            # Logic here...
    except KeyboardInterrupt:
        lidar.terminate()
        cam.release()
"""
with open("main.py", "w") as f:
    f.write(main_content)

print("SUCCESS! All files created in", os.getcwd())