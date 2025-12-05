import json
import os
import hashlib
import time

CONFIG_FILE = 'config.json'
LICENSE_FILE = 'license.dat'

def reset_admin():
    print("--- Reifenlager Manager Reset Tool ---")

    # 1. Admin Passwort zurücksetzen
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # Standard Hash für "admin123"
            default_hash = hashlib.sha256("admin123".encode()).hexdigest()
            data["admin_password_hash"] = default_hash

            with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=4)

            print("[OK] Admin-Passwort wurde auf 'admin123' zurückgesetzt.")
        except Exception as e:
            print(f"[FEHLER] Konnte config.json nicht bearbeiten: {e}")
    else:
        print("[INFO] config.json nicht gefunden. Es wird beim nächsten Start der Standard verwendet.")

    # 2. Lizenz / Produktschlüssel löschen
    if os.path.exists(LICENSE_FILE):
        try:
            os.remove(LICENSE_FILE)
            print("[OK] Lizenzdatei (Produktschlüssel) wurde gelöscht.")
        except Exception as e:
            print(f"[FEHLER] Konnte license.dat nicht löschen: {e}")
    else:
        print("[INFO] Keine Lizenzdatei gefunden.")

    print("\nFertig! Sie können die App nun neu starten.")
    print("Bitte geben Sie Ihren Produktschlüssel neu ein und ändern Sie das Admin-Passwort.")

if __name__ == "__main__":
    confirmation = input("Möchten Sie wirklich das Admin-Passwort zurücksetzen und die Lizenz löschen? (ja/nein): ")
    if confirmation.lower() in ["ja", "j", "yes", "y"]:
        reset_admin()
    else:
        print("Abbruch.")
