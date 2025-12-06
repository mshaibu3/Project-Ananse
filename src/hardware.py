import time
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
