import time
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
