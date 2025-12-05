import flet as ft
import socket
import webbrowser
import threading
import time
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

def open_browser_delayed(url):
    """Öffnet den Browser mit einer kurzen Verzögerung."""
    time.sleep(1.5) # Warte kurz, bis der Server läuft
    webbrowser.open(url)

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

    # Starte Browser-Öffner im Hintergrund
    threading.Thread(target=open_browser_delayed, args=(f"http://127.0.0.1:{port}",), daemon=True).start()

    # Host 0.0.0.0 allows access from other devices on the network
    # view=None verhindert, dass Flet automatisch 0.0.0.0 öffnet
    ft.app(target=app_main, view=None, port=port, host='0.0.0.0')
