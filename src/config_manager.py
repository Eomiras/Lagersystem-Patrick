import json
import os
import hashlib

CONFIG_FILE = 'config.json'

class ConfigManager:
    """
    Verwaltet die Konfiguration der Anwendung (Zeilen, Spalten, Admin-Passwort, Theme, Custom Names).

    ACHTUNG / SECURITY WARNING:
    In dieser Implementierung wird ein einfacher SHA-256 Hash für das Passwort verwendet.
    Dies dient nur als Proof-of-Concept. Für eine produktive Anwendung MUSS
    ein sicheres Hashing-Verfahren wie 'bcrypt' oder 'argon2' verwendet werden,
    um Brute-Force-Attacken zu erschweren. Speichern Sie Passwörter niemals im Klartext!
    """

    def __init__(self):
        self.rows = 10
        self.cols = 5
        self.theme_mode = "light" # Standard Theme
        # Standard-Passwort Admin: "admin123"
        self.admin_password_hash = hashlib.sha256("admin123".encode()).hexdigest()
        # Standard-Passwort Mitarbeiter: "user123"
        self.employee_password_hash = hashlib.sha256("user123".encode()).hexdigest()
        self.custom_slot_names = {} # Speichert individuelle Namen: "row_col": "Name"

        self.load_config()

    def load_config(self):
        """Lädt die Konfiguration aus der JSON-Datei."""
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.rows = data.get("rows", 10)
                    self.cols = data.get("cols", 5)
                    self.theme_mode = data.get("theme_mode", "light")
                    self.admin_password_hash = data.get("admin_password_hash", self.admin_password_hash)
                    self.employee_password_hash = data.get("employee_password_hash", self.employee_password_hash)
                    self.custom_slot_names = data.get("custom_slot_names", {})
            except Exception as e:
                print(f"Fehler beim Laden der Konfiguration: {e}")

    def save_config(self, rows, cols, new_employee_pw=None):
        """Speichert die neuen Dimensionen und optional ein neues Mitarbeiterpasswort. Behält Theme bei."""
        try:
            self.rows = int(rows)
            self.cols = int(cols)

            if new_employee_pw and new_employee_pw.strip():
                self.employee_password_hash = hashlib.sha256(new_employee_pw.strip().encode()).hexdigest()

            self._write_to_file()
            return True
        except ValueError:
            return False

    def save_theme(self, mode):
        """Speichert nur den Theme-Modus ('light' oder 'dark')."""
        if mode in ["light", "dark"]:
            self.theme_mode = mode
            self._write_to_file()
            return True
        return False

    def save_slot_name(self, row, col, name):
        """Speichert einen individuellen Namen für einen Lagerplatz."""
        key = f"{row}_{col}"
        if name and name.strip():
            self.custom_slot_names[key] = name.strip()
        else:
            # Wenn leer, Eintrag entfernen (Reset auf Automatik)
            if key in self.custom_slot_names:
                del self.custom_slot_names[key]
        self._write_to_file()

    def get_slot_name(self, row, col):
        """Gibt den individuellen Namen oder den Standard zurück."""
        key = f"{row}_{col}"
        return self.custom_slot_names.get(key, f"E{row+1}-P{col+1}")

    def _write_to_file(self):
        """Hilfsmethode zum Schreiben der JSON-Datei."""
        data = {
            "rows": self.rows,
            "cols": self.cols,
            "theme_mode": self.theme_mode,
            "admin_password_hash": self.admin_password_hash,
            "employee_password_hash": self.employee_password_hash,
            "custom_slot_names": self.custom_slot_names
        }
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4)

    def check_password(self, password):
        """Prüft das Admin-Passwort."""
        input_hash = hashlib.sha256(password.encode()).hexdigest()
        return input_hash == self.admin_password_hash

    def check_employee_password(self, password):
        """Prüft das Mitarbeiter-Passwort."""
        input_hash = hashlib.sha256(password.encode()).hexdigest()
        return input_hash == self.employee_password_hash
