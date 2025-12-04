from cryptography.fernet import Fernet
import json
import base64
import os

# Wir generieren einen Master-Schlüssel, der fest im Programmcode (oder in einer sicheren Umgebung) hinterlegt sein sollte.
# Für dieses Beispiel speichern wir ihn in einer Datei, damit license_manager.py ihn lesen kann.
# In einer echten Produktion würde man public/private key crypto verwenden oder den Key obfuskieren.

MASTER_KEY_FILE = "master.key"

def generate_master_key():
    if not os.path.exists(MASTER_KEY_FILE):
        key = Fernet.generate_key()
        with open(MASTER_KEY_FILE, "wb") as f:
            f.write(key)
        print(f"Master-Key generiert und in {MASTER_KEY_FILE} gespeichert.")
    else:
        print(f"Master-Key existiert bereits in {MASTER_KEY_FILE}.")

def load_master_key():
    with open(MASTER_KEY_FILE, "rb") as f:
        return f.read()

def generate_product_key(license_type="demo", duration_minutes=5):
    """
    Generiert einen verschlüsselten Produktschlüssel.
    :param license_type: "demo" oder "full"
    :param duration_minutes: Laufzeit in Minuten (nur für Demo relevant)
    """
    key = load_master_key()
    f = Fernet(key)

    data = {
        "type": license_type,
        "duration": duration_minutes if license_type == "demo" else -1,
        "random_salt": os.urandom(4).hex() # Um gleiche Keys zu vermeiden
    }

    json_data = json.dumps(data).encode()
    encrypted_data = f.encrypt(json_data)

    # Wir machen den Key etwas lesbarer (urlsafe base64)
    product_key = base64.urlsafe_b64encode(encrypted_data).decode()
    return product_key

if __name__ == "__main__":
    generate_master_key()

    print("\n--- KEY GENERATOR ---")
    print("1. Demo Key generieren (5 Min)")
    print("2. Vollversion Key generieren")

    choice = input("Auswahl: ")

    if choice == "1":
        pk = generate_product_key("demo", 5)
        print(f"\nGenerierter DEMO Key:\n{pk}")
    elif choice == "2":
        pk = generate_product_key("full")
        print(f"\nGenerierter VOLLVERSION Key:\n{pk}")
    else:
        print("Ungültige Auswahl")
