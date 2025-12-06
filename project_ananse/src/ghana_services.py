import time
import random

class GhanaServices:
    @staticmethod
    def dvla_lookup(plate):
        print(f"[API] Querying DVLA for {plate}...")
        time.sleep(0.5) # Simulate network lag
        
        # Mocking valid plates
        if "GR" in plate or "AS" in plate:
            return {
                "status": "found",
                "owner": "Kwame Mensah",
                "phone": "+233540000000",
                "make": "Toyota Hiace",
                "insurance_expiry": "2026-12-01"
            }
        return {"status": "not_found"}

    @staticmethod
    def send_sms_hubtel(phone, message):
        print(f"[SMS] Sending via HUBTEL to {phone}: '{message}'")
        return True

    @staticmethod
    def charge_momo_mtn(phone, amount, ref):
        print(f"[MOMO] Initiating Debit: GHS {amount} from {phone} (Ref: {ref})")
        time.sleep(1)
        
        # 90% Success Rate Simulation
        if random.random() > 0.1:
            print("[MOMO] Transaction Successful. Wallet Deducted.")
            return True
        else:
            print("[MOMO] Insufficient Funds. Lien placed on vehicle.")
            return False
