# Windows Firewall Konfiguration für Port 8550

Damit andere Geräte (Handy, Laptop) auf die Reifenlager-App zugreifen können, muss der Windows-Port 8550 für eingehende Verbindungen geöffnet werden.

## Anleitung (PowerShell)

1. Drücken Sie die **Windows-Taste** und tippen Sie `PowerShell` ein.
2. Klicken Sie rechts auf **"Als Administrator ausführen"**.
3. Kopieren Sie den folgenden Befehl, fügen Sie ihn in das PowerShell-Fenster ein und drücken Sie **Enter**:

```powershell
New-NetFirewallRule -DisplayName "Reifenlager App Port 8550" -Direction Inbound -LocalPort 8550 -Protocol TCP -Action Allow
```

## Überprüfung

Nachdem Sie den Befehl ausgeführt haben, sollte die Ausgabe "Success" oder ähnlich anzeigen. Starten Sie danach die App mit `python run_web.py` neu.

Falls es immer noch nicht funktioniert:
1. Prüfen Sie, ob das Netzwerkprofil auf **"Privat"** steht (Einstellungen -> Netzwerk & Internet).
2. Deaktivieren Sie testweise kurz die Firewall, um zu prüfen, ob es wirklich daran liegt.
