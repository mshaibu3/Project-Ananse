from ultralytics import YOLO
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
