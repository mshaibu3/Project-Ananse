class GhanaServices:
    @staticmethod
    def dvla_lookup(plate):
        return {"status": "found", "phone": "+233540000000"}
    @staticmethod
    def send_sms_hubtel(phone, msg):
        print(f"SMS sent to {phone}")
    @staticmethod
    def charge_momo_mtn(phone, amt, ref):
        print(f"Charged {amt} GHS")
