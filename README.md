# Reifenlager Manager

Der **Reifenlager Manager** ist eine moderne, web-basierte Anwendung zur Verwaltung von Reifeneinlagerungen für Werkstätten und Autohäuser. Entwickelt mit Python und dem Flet-Framework, bietet das System eine benutzerfreundliche Oberfläche, die sowohl auf Desktop-PCs als auch auf mobilen Endgeräten (Smartphones, Tablets) im lokalen Netzwerk optimal funktioniert.

## Funktionen

*   **Visuelles Gitter-System:** Übersichtliche Darstellung aller Lagerplätze (Ebenen und Plätze). Farbliche Kennzeichnung (Grün = Belegt, Grau = Leer).
*   **Einfache Verwaltung:**
    *   **Einlagern:** Erfassung von Kundendaten, Fahrzeug, Kennzeichen und Reifentyp.
    *   **Auslagern:** Schnelle Freigabe von Plätzen per Klick.
    *   **Bearbeiten:** Nachträgliche Änderung von Kundendaten.
*   **Responsive Design:** Die Oberfläche passt sich automatisch an die Bildschirmgröße an – ideal für die Nutzung mit dem Smartphone direkt im Lager.
*   **Netzwerkfähig:** Zugriff von allen Geräten im lokalen WLAN/LAN möglich.
*   **Logbuch:** Automatische Protokollierung aller Ein- und Auslagerungen mit Zeitstempel.
*   **Admin-Bereich:** Passwortgeschützte Einstellungen zur Konfiguration der Lagergröße (Zeilen/Spalten) und Pflichtfelder.
*   **Lizenzsystem:** Unterstützung für Demo- (zeitbegrenzt) und Vollversionen.

## Technologie

Das Projekt basiert auf folgenden Technologien:
*   **Python 3:** Backend-Logik.
*   **Flet:** UI-Framework (basierend auf Flutter) für Python.
*   **JSON:** Lokale Datenspeicherung (`reifenlager.json`) und Konfiguration (`config.json`), keine externe Datenbank erforderlich.

## Installation & Start

### Voraussetzungen
*   Installiertes Python (3.x).
*   Installiertes Flet-Paket:
    ```bash
    pip install flet cryptography
    ```

### Starten der Anwendung
Starten Sie den Server auf Ihrem Hauptrechner (Windows):

```bash
python run_web.py
```

Das Terminal zeigt Ihnen nun die lokale Adresse an, z.B.:
```
Lokal auf diesem PC:  http://127.0.0.1:8550
Im Netzwerk erreichbar: http://192.168.1.42:8550
```
Geben Sie die Netzwerk-Adresse auf Ihrem Handy oder Tablet ein, um die App zu öffnen.

## Firewall & Netzwerkzugriff

Damit andere Geräte auf den Server zugreifen können, muss der Port **8550** in der Windows-Firewall geöffnet sein.

1.  Führen Sie das beiliegende Skript `FIREWALL_RULES.ps1` als Administrator aus (Rechtsklick -> "Mit PowerShell ausführen").
2.  Weitere Details finden Sie in der Datei `FIREWALL_SETUP.md`.

## Lizenzierung

Beim ersten Start werden Sie aufgefordert, einen Produktschlüssel einzugeben und ein Admin-Passwort festzulegen.
Für Testzwecke kann mit `keygen.py` ein neuer Schlüssel generiert werden (benötigt `master.key`).
