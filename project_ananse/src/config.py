import os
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
