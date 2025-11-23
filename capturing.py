import os
import subprocess
from datetime import datetime
import time
import threading

# --- LED Imports (using functional libraries) ---
import board
import neopixel_spi as neospi

# --- Project Configuration ---
PROJECT_DIR = "/home/schmiru/Kombucha_Fermentation" 
DATA_DIR = os.path.join(PROJECT_DIR, "data")
CAMERA_EXE = "rpicam-still" 

# --- LED Configuration ---
LED_COUNT = 70       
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
    
    # Base command list with resolution, AF removed for "stock" behavior
    command = [
        CAMERA_EXE, 
        "--camera", str(camera_index), 
        "-o", full_path, 
        "--timeout", "1000",
        "--width", "1920", "--height", "1080", # Full HD Resolution
        # AF settings removed: Camera will use its default focus setting (fixed or auto)
    ]

    # Log the full command for debugging purposes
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

# --- Automatic Capture Loop ---

def automatic_capture_loop(interval_minutes, running_flag, log_list):
    """
    Background thread function to handle timed captures.
    
    Args:
        interval_minutes (int): Time between cycles in minutes.
        running_flag (list): A mutable list containing a single boolean [True/False] 
                             to signal the loop to continue or stop.
        log_list (list): The shared list used to append log messages.
    """
    interval_seconds = interval_minutes * 60
    
    while running_flag[0]: # Check the shared flag
        log_message = f"--- Starting Capture Cycle ({datetime.now().strftime('%H:%M:%S')}) ---"
        log_list.append(log_message)
        
        # 1. Turn LEDs ON
        log_led_on = control_leds('ON')
        log_list.append(log_led_on)
        time.sleep(1) # Give LEDs a moment to stabilize

        # 2. Capture Cam 0
        log_cam0 = capture_image(0)
        log_list.append(log_cam0)

        # 3. Wait (for resource release/system stability) and Capture Cam 1
        time.sleep(25) 
        log_cam1 = capture_image(1)
        log_list.append(log_cam1)

        # 4. Turn LEDs OFF
        log_led_off = control_leds('OFF')
        log_list.append(log_led_off)

        # Update status and wait for the next interval
        log_next = f"Cycle Complete. Next capture in {interval_minutes} minutes."
        log_list.append(log_next)
        
        # --- Sleep for the configured interval, checking the flag periodically ---
        sleep_time = 0
        while sleep_time < interval_seconds and running_flag[0]:
            time.sleep(1)
            sleep_time += 1
            
    # Final cleanup when the loop exits
    control_leds('OFF')