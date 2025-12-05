# Skript zum Öffnen des Ports 8550 für die Reifenlager App
# Bitte als Administrator ausführen!

Write-Host "Konfiguriere Windows Firewall für Reifenlager App (Port 8550)..." -ForegroundColor Cyan

# 1. TCP Port 8550 öffnen
try {
    New-NetFirewallRule -DisplayName "Reifenlager App Port 8550" -Direction Inbound -LocalPort 8550 -Protocol TCP -Action Allow -ErrorAction Stop
    Write-Host "[OK] Port 8550 (TCP) wurde erfolgreich geöffnet." -ForegroundColor Green
} catch {
    Write-Host "[INFO] Regel existiert möglicherweise bereits oder Zugriff verweigert." -ForegroundColor Yellow
    Write-Host "Fehler: $_" -ForegroundColor Red
}

# 2. UDP Port 8550 ebenfalls öffnen (manchmal hilfreich für Discovery, hier optional)
try {
    New-NetFirewallRule -DisplayName "Reifenlager App Port 8550 UDP" -Direction Inbound -LocalPort 8550 -Protocol UDP -Action Allow -ErrorAction Stop
    Write-Host "[OK] Port 8550 (UDP) wurde erfolgreich geöffnet." -ForegroundColor Green
} catch {
    # Ignorieren
}

Write-Host ""
Write-Host "Fertig! Bitte prüfen Sie nun, ob der Zugriff vom Handy klappt."
Write-Host "Falls nicht: Starten Sie den PC einmal neu."
Write-Host "Drücken Sie eine beliebige Taste zum Beenden..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
