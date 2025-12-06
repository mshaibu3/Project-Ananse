import time
import multiprocessing
import threading
from src.config import Config
from src.hardware import LidarProcess, Camera
from src.ai_engine import AIEngine
from src.database import SecureVault
from src.ghana_services import GhanaServices

# --- SIMULATOR: This lets you type speeds manually ---
def input_simulator(shared_speed):
    time.sleep(1) 
    print("\n" + "="*40)
    print(" [SIMULATION MODE ENABLED] ")
    print(" Type a speed (e.g., 120) and hit ENTER")
    print("="*40 + "\n")
    
    while True:
        try:
            # We add a check for EOFError here
            val = input("Enter Speed > ")
            if val.strip():
                shared_speed.value = float(val)
        except ValueError:
            print("Invalid number.")
        except (EOFError, KeyboardInterrupt):
            # If user hits CTRL+C, just exit the loop quietly
            break

def main():
    print("--- PROJECT ANANSE: GHOST COP SYSTEM STARTING ---")
    multiprocessing.freeze_support()

    # 1. Init Virtual Hardware
    shared_speed = multiprocessing.Value('d', 0.0)
    
    # Init AI & Camera
    print("[INIT] Connecting to Camera & AI Engine...")
    cam = Camera(Config.CAMERA_INDEX)
    ai = AIEngine()
    vault = SecureVault()
    
    # 2. Start the Keyboard Simulator
    sim_thread = threading.Thread(target=input_simulator, args=(shared_speed,))
    sim_thread.daemon = True
    sim_thread.start()
    
    print("[SYSTEM] ARMED AND READY. WAITING FOR TARGETS...")
    
    try:
        last_trigger = 0
        
        while True:
            # Read the speed you typed
            current_speed = shared_speed.value
            
            # TRIGGER LOGIC: Check if speed > Limit (80)
            if current_speed > Config.LIMITS['car']: 
                
                # Cooldown: Wait 5 seconds before fining same car
                if time.time() - last_trigger > 5:
                    print(f"\n\n[!!! TRIGGER !!!] VIOLATION DETECTED @ {current_speed:.1f} km/h")
                    
                    # A. Take Photo
                    print("[1/4] Capturing Evidence Photo...")
                    img_path, frame = cam.take_photo()
                    
                    if img_path:
                        # B. AI Analysis
                        print("[2/4] Analyzing Vehicle Type...")
                        v_type = ai.analyze_vehicle_type(img_path)
                        print(f"      > Identified: {v_type.upper()}")
                        
                        # C. Read Plate
                        print("[3/4] Reading License Plate...")
                        plate = ai.read_ghana_plate(frame)
                        
                        # Mock logic if camera sees nothing (e.g. your face)
                        if not plate:
                            print("      > (No plate visible, using SIM-PLATE-01)")
                            plate = "GR-SIM-24"

                        print(f"      > Plate: {plate}")
                            
                        # D. Charge the Driver
                        print("[4/4] Sending Fine to Mobile Money...")
                        owner = GhanaServices.dvla_lookup(plate)
                        
                        if owner['status'] == 'found':
                            msg = f"Speeding Fine: GHS {Config.FINE_AMOUNT}"
                            GhanaServices.send_sms_hubtel(owner['phone'], msg)
                            GhanaServices.charge_momo_mtn(owner['phone'], Config.FINE_AMOUNT, plate)
                            vault.store_violation(plate, current_speed, v_type, img_path, owner)
                    
                    # Reset speed to 0 
                    shared_speed.value = 0.0 
                    last_trigger = time.time()
                    print("\n[SYSTEM] Resuming Patrol... (Ready for next car)\n")
                    
            time.sleep(0.1)
            
    except KeyboardInterrupt:
        print("\n[SYSTEM] Shutting down...")
        cam.release()

if __name__ == "__main__":
    main()