import time
import multiprocessing
import threading
from src.config import Config
from src.hardware import LidarProcess, Camera
from src.ai_engine import AIEngine
from src.database import SecureVault
from src.ghana_services import GhanaServices

# --- SIMULATOR FUNCTION ---
def input_simulator(shared_speed):
    """
    This runs in the background. 
    It lets you type a speed (like 120) and press Enter 
    to trick the system into thinking the LiDAR saw a fast car.
    """
    print("\n[SIMULATION MODE ENABLED]")
    print("Type a speed (e.g., 40, 90, 150) and hit ENTER to test.")
    while True:
        try:
            # Read user input from the terminal
            user_input = input() 
            # Update the shared variable that the main loop is watching
            val = float(user_input)
            shared_speed.value = val
        except ValueError:
            print("Please enter a valid number.")
        except EOFError:
            break

def main():
    print("--- PROJECT ANANSE: GHOST COP SYSTEM STARTING ---")
    
    # Fix for Windows multiprocessing
    multiprocessing.freeze_support()

    # 1. Init Virtual Hardware
    shared_speed = multiprocessing.Value('d', 0.0)
    
    # We won't start the real LiDAR process to avoid errors, 
    # since you don't have the sensor plugged in.
    # lidar = LidarProcess(...) 
    
    cam = Camera(Config.CAMERA_INDEX)
    ai = AIEngine()
    vault = SecureVault()
    
    # 2. Start the Keyboard Simulator
    sim_thread = threading.Thread(target=input_simulator, args=(shared_speed,))
    sim_thread.daemon = True
    sim_thread.start()
    
    print("[SYSTEM] ARMED AND READY.")
    
    try:
        last_trigger = 0
        
        while True:
            # Read the speed (which you type in the terminal)
            current_speed = shared_speed.value
            
            # If speed is high, show radar status
            if current_speed > 10:
                print(f"\r[RADAR] Target: {current_speed:.1f} km/h   ", end="")
            
            # TRIGGER LOGIC: Check if speed > Limit (80)
            if current_speed > Config.LIMITS['car']: 
                
                # Cooldown: Wait 5 seconds before fining the same car again
                if time.time() - last_trigger > 5:
                    print(f"\n\n[!!! TRIGGER !!!] VIOLATION DETECTED @ {current_speed:.1f} km/h")
                    
                    # A. Take Photo
                    print("[1/4] Capturing Image...")
                    img_path, frame = cam.take_photo()
                    
                    if img_path:
                        # B. AI Analysis
                        print("[2/4] Analyzing Vehicle Type...")
                        v_type = ai.analyze_vehicle_type(img_path)
                        print(f"      > Identified: {v_type.upper()}")
                        
                        # C. Read Plate
                        print("[3/4] Reading License Plate...")
                        plate = ai.read_ghana_plate(frame)
                        
                        # Mock logic if camera is pointing at nothing
                        if not plate:
                            print("      > (Camera saw nothing, simulating plate 'GR-SIM-24')")
                            plate = "GR-SIM-24"

                        print(f"      > Plate: {plate}")
                            
                        # D. Charge the Driver
                        print("[4/4] Contacting DVLA & MTN...")
                        owner = GhanaServices.dvla_lookup(plate)
                        
                        if owner['status'] == 'found':
                            msg = f"Speeding Fine: GHS {Config.FINE_AMOUNT}"
                            GhanaServices.send_sms_hubtel(owner['phone'], msg)
                            GhanaServices.charge_momo_mtn(owner['phone'], Config.FINE_AMOUNT, plate)
                            vault.store_violation(plate, current_speed, v_type, img_path, owner)
                    
                    # Reset speed to 0 so it doesn't keep triggering
                    shared_speed.value = 0.0 
                    last_trigger = time.time()
                    print("\n[SYSTEM] Resuming Patrol... (Type new speed)\n")
                    
            time.sleep(0.1)
            
    except KeyboardInterrupt:
        print("\n[SYSTEM] Shutting down...")
        cam.release()

if __name__ == "__main__":
    main()