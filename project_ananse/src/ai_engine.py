from ultralytics import YOLO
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
