import serial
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
                    if ser.read() == b'\x59' and ser.read() == b'\x59':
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
