import os
from dotenv import load_dotenv
load_dotenv()
class Config:
    LIDAR_PORT = os.getenv("LIDAR_PORT", "COM3")
    BAUD_RATE = 115200
    CAMERA_INDEX = int(os.getenv("CAMERA_INDEX", 0))
    LIMITS = {"car": 80.0, "truck": 60.0, "bus": 60.0, "motorcycle": 80.0}
    FINE_AMOUNT = float(os.getenv("FINE_AMOUNT_GHS", 250.0))
    KEY = None 
