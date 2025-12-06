import time
import multiprocessing
import threading
from src.config import Config
from src.hardware import LidarProcess, Camera
from src.ai_engine import AIEngine
from src.database import SecureVault
from src.ghana_services import GhanaServices

def input_simulator(shared_speed):
    """Allows you to type speeds in the terminal to test the system"""
    print("\n[SIMULATION MODE] Type a speed (e.g., 120) and hit Enter to test.")
    while True:
        try:
            val = input()
            shared_speed.value = float(val)
        except:
            pass

def main():
    print("--- PROJECT ANANSE: GHOST COP SYSTEM STARTING ---")
    
    # Windows fix for multiprocessing
    multiprocessing.freeze_support()

    # 1. Start Hardware (Background Processes)
    shared_speed = multiprocessing.Value('d', 0.0)
    lidar = LidarProcess(Config.LIDAR_PORT, Config.BAUD_RATE, shared_speed)
    lidar.start()
    
    cam = Camera(Config.CAMERA_INDEX)
    ai = AIEngine()
    vault = SecureVault()
    
    # 2. Start Input Simulator (Since you don't have a LiDAR yet)
    sim_thread = threading.Thread(target=input_simulator, args=(shared_speed,))
    sim_thread.daemon = True
    sim_thread.start()
    
    print("[SYSTEM] ARMED AND READY.")
    
    try:
        last_trigger_time = 0
        
        while True:
            # Get current speed (from LiDAR or your typed input)
            current_speed = shared_speed.value
            
            # If speed is high, show it on the "Radar"
            if current_speed > 10:
                print(f"\r[RADAR] Tracking Target: {current_speed:.1f} km/h   ", end="")
            
            # TRIGGER: Check if speed exceeds the Car Limit (80 km/h)
            if current_speed > Config.LIMITS['car']: 
                
                # Cooldown (Don't fine the same car twice in 5 seconds)
                if time.time() - last_trigger_time > 5:
                    print(f"\n\n[!!! TRIGGER !!!] VIOLATION DETECTED @ {current_speed:.1f} km/h")
                    
                    # A. Capture Evidence
                    print("[1/4] Capturing Image...")
                    img_path, frame = cam.take_photo()
                    
                    if img_path:
                        # B. AI Analysis
                        print("[2/4] Analyzing Vehicle Type...")
                        v_type = ai.analyze_vehicle_type(img_path)
                        limit = Config.LIMITS.get(v_type, 80.0)
                        print(f"      > Identified: {v_type.upper()} (Limit: {limit} km/h)")
                        
                        # C. Plate Reading
                        print("[3/4] Reading License Plate...")
                        plate = ai.read_ghana_plate(frame)
                        
                        if plate:
                            print(f"      > Plate: {plate}")
                            
                            # D. Ghana API Services
                            print("[4/4] Contacting DVLA & MTN...")
                            owner = GhanaServices.dvla_lookup(plate)
                            
                            if owner['status'] == 'found':
                                GhanaServices.send_sms_hubtel(owner['phone'], f"Speeding Fine: GHS {Config.FINE_AMOUNT}")
                                GhanaServices.charge_momo_mtn(owner['phone'], Config.FINE_AMOUNT, plate)
                                vault.store_violation(plate, current_speed, v_type, img_path, owner)
                            else:
                                print("      > Error: Unregistered Vehicle")
                        else:
                            print("      > AI could not read text (Simulating 'GR-TEST-24')...")
                            # Mocking a plate for demo purposes if camera sees nothing
                            mock_plate = "GR-TEST-24"
                            owner = GhanaServices.dvla_lookup(mock_plate)
                            GhanaServices.send_sms_hubtel(owner['phone'], "TEST FINE")
                            vault.store_violation(mock_plate, current_speed, v_type, img_path, owner)

                    last_trigger_time = time.time()
                    print("\n[SYSTEM] Resuming Patrol...\n")
                    
            time.sleep(0.1)
            
    except KeyboardInterrupt:
        print("\n[SYSTEM] Shutting down...")
        lidar.terminate()
        cam.release()

if __name__ == "__main__":
    main()