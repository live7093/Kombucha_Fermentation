import os
import subprocess
from datetime import datetime
import time
# threading wird hier nicht mehr benötigt

# --- LED Imports (using functional libraries) ---
import board
import neopixel_spi as neospi

# --- Project Configuration ---
PROJECT_DIR = "/home/schmiru/Kombucha_Fermentation" 
DATA_DIR = os.path.join(PROJECT_DIR, "data")
CAMERA_EXE = "rpicam-still" 

# --- LED Configuration ---
LED_COUNT = 50       # WICHTIG: Die Anzahl der angeschlossenen LEDs (bitte bei Bedarf anpassen)
LED_BRIGHTNESS = 0.5  

# Global variables for hardware status and objects
pixels = None
LED_INIT_STATUS = "LEDs not yet initialized."

# Initialize the SPI bus and NeoPixel strip once at the start
try:
    spi = board.SPI()
    pixels = neospi.NeoPixel_SPI(
        spi, 
        LED_COUNT, 
        brightness=LED_BRIGHTNESS, 
        auto_write=False
    )
    LED_INIT_STATUS = "SPI LEDs initialized and ready."
except Exception as e:
    LED_INIT_STATUS = f"LED CRITICAL FAILURE (SPI): {e}"
    pixels = None


# --- Camera Control Function ---
def capture_image(camera_index):
    """Executes the rpicam-still command with explicit resolution and default focus."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_name = f"cam{camera_index}_{timestamp}.jpg"
    full_path = os.path.join(DATA_DIR, file_name)
    
    # Base command list with resolution (lange Flags für Stabilität)
    command = [
        CAMERA_EXE, 
        "--camera", str(camera_index), 
        "-o", full_path, 
        "--timeout", "1000",
        "--width", "1920", "--height", "1080", # Full HD Resolution
    ]

    full_command_str = " ".join(command)
    
    try:
        subprocess.run(command, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return f"✅ Success: {file_name} captured."
    except subprocess.CalledProcessError as e:
        return f"❌ ERROR: cam{camera_index} failed. Command: {full_command_str}. Output: {e.stderr.decode()}"
    except FileNotFoundError:
        return f"❌ CRITICAL ERROR: Camera executable '{CAMERA_EXE}' not found. Command: {full_command_str}"

# --- LED Control Function ---
def control_leds(action):
    """Turns the LEDs ON, OFF, or runs a TEST pattern."""
    if pixels is None:
        return f"LED Error: {LED_INIT_STATUS}"

    def set_color_and_show(color_tuple):
        pixels.fill(color_tuple) 
        pixels.show()

    if action == 'ON':
        set_color_and_show((255, 255, 255)) # White
        return "💡 LEDs ON."
    elif action == 'OFF':
        set_color_and_show((0, 0, 0)) # Off
        return "⚫ LEDs OFF."
    
    return f"❓ Unknown LED action: {action}"

# --- Shared Single Capture Cycle ---
def run_capture_cycle():
    """Führt einen einzelnen Aufnahmezyklus (EIN, Aufnahme, AUS) aus."""
    log_messages = []
    
    # 1. Turn LEDs ON
    log_led_on = control_leds('ON')
    log_messages.append(log_led_on)
    time.sleep(1) 

    # 2. Capture Cam 0
    log_cam0 = capture_image(0)
    log_messages.append(log_cam0)

    # 3. Wait and Capture Cam 1
    time.sleep(25) 
    log_cam1 = capture_image(1)
    log_messages.append(log_cam1)

    # 4. Turn LEDs OFF
    log_led_off = control_leds('OFF')
    log_messages.append(log_led_off)

    return "\n".join(log_messages)

if __name__ == '__main__':
    # When run directly, this script executes a single capture cycle
    print(run_capture_cycle())