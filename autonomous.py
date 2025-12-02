import sys
import time
import os
from logic import run_capture_cycle, control_leds, LED_INIT_STATUS

# --- Konfiguration für autonomen Betrieb ---
# Wenn Cron verwendet wird, ist dies nur ein Hinweis auf das Intervall -> Für Protokollierungszwecke
CAPTURE_INTERVAL_MINUTES = 60

# PFAD ZUR KONTROLLE: Dieses Skript wird nur ausgeführt, wenn diese Datei existiert.
PROJECT_DIR = "/home/schmiru/Kombucha_Fermentation"
CONTROL_FILE_PATH = os.path.join(PROJECT_DIR, "CAPTURE_ACTIVE.flag")
# ------------------------------------------

def main_execution():
    """
    Führt einen EINZELNEN Aufnahmezyklus aus (für Cron).
    Gesteuert durch die Anwesenheit der CAPTURE_ACTIVE.flag Datei.
    """
    
    # --- PRÜFUNG DER WÄCHTER-DATEI ---
    if not os.path.exists(CONTROL_FILE_PATH):
        # Wenn die Kontrolldatei NICHT existiert, beenden wir das Skript sofort (inaktiv).
        print(f"[{time.strftime('%H:%M:%S')}] Scheduler ist inaktiv. Kontrolldatei fehlt: {CONTROL_FILE_PATH}")
        sys.exit(0)
    # ---------------------------------
    
    # LEDs ausschalten, falls sie von einem früheren, fehlgeschlagenen Durchlauf hängen geblieben sind
    control_leds('OFF') 
    
    print(f"Autonomous Scheduler (Single Cycle) gestartet. Intervall: {CAPTURE_INTERVAL_MINUTES} Minuten.")
    print(f"LED Status: {LED_INIT_STATUS}")
    
    try:
        # Führe einen einzelnen Aufnahmezyklus aus
        log_output = run_capture_cycle()
        
        # Log-Ausgabe
        print(log_output)
        print(f"Zyklus abgeschlossen. Cron startet erneut in {CAPTURE_INTERVAL_MINUTES} Minuten.")
        
    except Exception as e:
        # Fehlerbehandlung
        print(f"Kritischer Fehler im Aufnahmezyklus: {e}. LEDs werden ausgeschaltet.")
        control_leds('OFF')
        sys.exit(1) # Beende mit Fehlercode, um den Fehler in der Log-Datei festzuhalten


if __name__ == "__main__":
    main_execution()