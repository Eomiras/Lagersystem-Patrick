import flet as ft
import socket
# Importiere die main-Funktion statt der Klasse, da main.py jetzt modular aufgebaut ist
from main import main as app_main

def get_local_ip():
    """Versucht, die primäre lokale IP-Adresse zu ermitteln."""
    try:
        # Verbinde mit einem öffentlichen DNS, um die genutzte Schnittstelle zu finden
        # Es werden keine Daten gesendet.
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

if __name__ == "__main__":
    port = 8550
    local_ip = get_local_ip()

    print("---------------------------------------------------------")
    print(f"Der Server startet auf Port {port}...")
    print(f"Lokal auf diesem PC:  http://127.0.0.1:{port}")
    print(f"Im Netzwerk erreichbar: http://{local_ip}:{port}")
    print("---------------------------------------------------------")
    print("HINWEIS: Falls der Zugriff von anderen Geräten nicht klappt,")
    print("prüfen Sie die Firewall-Einstellungen (siehe FIREWALL_SETUP.md).")
    print("---------------------------------------------------------")

    # Host 0.0.0.0 allows access from other devices on the network
    ft.app(target=app_main, view=ft.AppView.WEB_BROWSER, port=port, host='0.0.0.0')
