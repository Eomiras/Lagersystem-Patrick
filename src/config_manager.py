import json
import os
import hashlib

CONFIG_FILE = 'config.json'

class ConfigManager:
    """
    Verwaltet die Konfiguration der Anwendung (Zeilen, Spalten, Admin-Passwort).

    ACHTUNG / SECURITY WARNING:
    In dieser Implementierung wird ein einfacher SHA-256 Hash für das Passwort verwendet.
    Dies dient nur als Proof-of-Concept. Für eine produktive Anwendung MUSS
    ein sicheres Hashing-Verfahren wie 'bcrypt' oder 'argon2' verwendet werden,
    um Brute-Force-Attacken zu erschweren. Speichern Sie Passwörter niemals im Klartext!
    """

    def __init__(self):
        self.rows = 10
        self.cols = 5
        # Standard-Passwort Admin: "admin123"
        self.admin_password_hash = hashlib.sha256("admin123".encode()).hexdigest()
        # Standard-Passwort Mitarbeiter: "user123"
        self.employee_password_hash = hashlib.sha256("user123".encode()).hexdigest()

        self.load_config()

    def load_config(self):
        """Lädt die Konfiguration aus der JSON-Datei."""
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.rows = data.get("rows", 10)
                    self.cols = data.get("cols", 5)
                    self.admin_password_hash = data.get("admin_password_hash", self.admin_password_hash)
                    self.employee_password_hash = data.get("employee_password_hash", self.employee_password_hash)
            except Exception as e:
                print(f"Fehler beim Laden der Konfiguration: {e}")

    def save_config(self, rows, cols, new_employee_pw=None):
        """Speichert die neuen Dimensionen und optional ein neues Mitarbeiterpasswort."""
        try:
            self.rows = int(rows)
            self.cols = int(cols)

            if new_employee_pw and new_employee_pw.strip():
                self.employee_password_hash = hashlib.sha256(new_employee_pw.strip().encode()).hexdigest()

            data = {
                "rows": self.rows,
                "cols": self.cols,
                "admin_password_hash": self.admin_password_hash,
                "employee_password_hash": self.employee_password_hash
            }

            with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=4)
            return True
        except ValueError:
            return False

    def check_password(self, password):
        """Prüft das Admin-Passwort."""
        input_hash = hashlib.sha256(password.encode()).hexdigest()
        return input_hash == self.admin_password_hash

    def check_employee_password(self, password):
        """Prüft das Mitarbeiter-Passwort."""
        input_hash = hashlib.sha256(password.encode()).hexdigest()
        return input_hash == self.employee_password_hash
