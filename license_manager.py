from cryptography.fernet import Fernet
import json
import os
import base64
import time

LICENSE_FILE = "license.dat"
MASTER_KEY_FILE = "master.key" # Muss identisch zu keygen.py sein

class LicenseManager:
    def __init__(self):
        self.master_key = self._load_master_key()
        self.fernet = Fernet(self.master_key)

    def _load_master_key(self):
        # In einer echten App wäre dieser Key hartkodiert oder besser geschützt.
        # Hier lesen wir ihn aus der Datei, die keygen.py erstellt hat.
        if not os.path.exists(MASTER_KEY_FILE):
             raise Exception("Master Key fehlt! Bitte zuerst keygen.py ausführen.")
        with open(MASTER_KEY_FILE, "rb") as f:
            return f.read()

    def validate_key(self, product_key):
        """Entschlüsselt und prüft den Key-String."""
        try:
            # Base64 decode
            encrypted_data = base64.urlsafe_b64decode(product_key)
            # Decrypt
            decrypted_data = self.fernet.decrypt(encrypted_data)
            # JSON decode
            data = json.loads(decrypted_data)
            return data
        except Exception as e:
            print(f"Key ungültig: {e}")
            return None

    def activate_license(self, product_key, admin_password):
        """Aktiviert die Lizenz und speichert sie lokal."""
        license_data = self.validate_key(product_key)
        if not license_data:
            return False, "Ungültiger Produktschlüssel."

        # Wir speichern: Key-Daten + Aktivierungszeitpunkt + Admin Hash
        # Hinweis: Admin PW speichern wir hier simuliert als Klartext im JSON (für den Prototyp),
        # in Produktion sollte es gehasht (argon2/bcrypt) gespeichert werden.

        storage_data = {
            "license": license_data,
            "activated_at": time.time(),
            "admin_password": admin_password, # TODO: Hash this!
            "product_key": product_key
        }

        # Wir verschlüsseln die lokale Lizenzdatei erneut, damit man sie nicht einfach editieren kann
        encrypted_storage = self.fernet.encrypt(json.dumps(storage_data).encode())

        with open(LICENSE_FILE, "wb") as f:
            f.write(encrypted_storage)

        return True, "Aktivierung erfolgreich."

    def load_license(self):
        """Lädt und prüft die gespeicherte Lizenz."""
        if not os.path.exists(LICENSE_FILE):
            return None # Keine Lizenz

        try:
            with open(LICENSE_FILE, "rb") as f:
                encrypted_storage = f.read()

            storage_json = self.fernet.decrypt(encrypted_storage)
            storage_data = json.loads(storage_json)

            # Prüfe Ablauf bei Demo
            license_info = storage_data["license"]
            if license_info["type"] == "demo":
                elapsed = (time.time() - storage_data["activated_at"]) / 60 # Minuten
                if elapsed > license_info["duration"]:
                    return {"status": "expired", "data": storage_data}

            return {"status": "valid", "data": storage_data}

        except Exception as e:
            print(f"Fehler beim Laden der Lizenz: {e}")
            return None # Beschädigt

    def check_admin_password(self, password):
        license_state = self.load_license()
        if not license_state or license_state["status"] != "valid":
            return False

        saved_pw = license_state["data"].get("admin_password")
        return password == saved_pw
