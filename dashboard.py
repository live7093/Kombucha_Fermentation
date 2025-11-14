import os
import subprocess
from datetime import datetime
import streamlit as st
import time
# --- LED Imports (using functional libraries) ---
import board
import neopixel_spi as neospi

# --- Project Configuration ---
# NOTE: This path MUST be correct for your Pi user
PROJECT_DIR = "/home/schmiru/Kombucha_Fermentation" 
DATA_DIR = os.path.join(PROJECT_DIR, "data")
CAMERA_EXE = "rpicam-still" 

# --- LED Configuration ---
LED_COUNT = 70       # Your actual number of LEDs
LED_PIN = board.D18  # GPIO 18, Pin 12 on the RPi header (PWM method)
LED_BRIGHTNESS = 0.5  # Brightness from 0.0 to 1.0

# Initialize the SPI bus first
spi = board.SPI()

# Initialize the NeoPixel_SPI strip
try:
    pixels = neospi.NeoPixel_SPI(
        spi, 
        LED_COUNT, 
        brightness=LED_BRIGHTNESS, 
        auto_write=False
    )
    st.session_state['led_status'] = "SPI LEDs initialized and ready."
except Exception as e:
    st.session_state['led_status'] = f"LED CRITICAL FAILURE (SPI): {e}"
    pixels = None


# --- Camera Function (Modified for Streamlit) ---
def capture_image(camera_index):
    """Executes the rpicam-still command with Macro autofocus for Camera 1."""
    # NOTE: Assuming CAMERA_EXE and DATA_DIR are defined globally in dashboard.py
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_name = f"cam{camera_index}_{timestamp}.jpg"
    full_path = os.path.join(DATA_DIR, file_name)
    
    # Base command list
    command = [
        CAMERA_EXE, 
        "--camera", str(camera_index), 
        "-o", full_path, 
        "--timeout", "1000"
    ]

    # --- Apply Macro Focus ONLY to Camera 1 ---
    if camera_index == 1:
        # Use Continuous AF mode and set the AF range to Macro (closest focus)
        command.extend(["--af-mode", "Continuous", "--af-range", "Macro"]) 
        
    # For Camera 0, the base command list is executed without special focus flags.

    try:
        subprocess.run(command, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        st.session_state['status'] = f"✅ Success! Captured: {file_name} from Camera {camera_index} (Focus applied)"
    except subprocess.CalledProcessError as e:
        st.session_state['status'] = f"❌ ERROR capturing cam{camera_index}. Output: {e.stderr.decode()}"
    except FileNotFoundError:
        st.session_state['status'] = f"❌ CRITICAL ERROR: Camera executable '{CAMERA_EXE}' not found."


# --- LED Control Function ---
def control_leds(action):
    # If the hardware failed to initialize, prevent crashes
    if pixels is None:
        st.session_state['status'] = st.session_state.get('led_status', "System Error: LEDs not initialized.")
        return

    # Helper function for setting all pixels
    def set_color_and_show(color_tuple):
        pixels.fill(color_tuple) 
        pixels.show()

    if action == 'ON':
        set_color_and_show((255, 255, 255)) # White
        st.session_state['status'] = "💡 LEDs turned ON (White)."
        
    elif action == 'OFF':
        set_color_and_show((0, 0, 0)) # Off
        st.session_state['status'] = "⚫ LEDs turned OFF."
        
    elif action == 'TEST':
        # Simple test: flash Red, Green, Blue
        set_color_and_show((255, 0, 0)); time.sleep(0.5)
        set_color_and_show((0, 255, 0)); time.sleep(0.5)
        set_color_and_show((0, 0, 255)); time.sleep(0.5)
        set_color_and_show((0, 0, 0)) # Turn off at the end
        st.session_state['status'] = "🌈 LED Test Pattern run."
        
    else:
        st.session_state['status'] = f"❓ Unknown LED action: {action}"

# --- Streamlit Page Setup ---

# Initialize status message
if 'status' not in st.session_state:
    st.session_state['status'] = "System Ready."

st.set_page_config(layout="centered")
st.title("🧪 Kombucha Monitoring System Dashboard")

# Display Status
st.markdown("---")
st.subheader("System Status")
st.info(f"**Status:** {st.session_state['status']}")
st.text(f"Data Location: {DATA_DIR}")
st.markdown("---")


# --- Camera Tests ---
st.subheader("📸 Camera Tests")

col1, col2 = st.columns(2)

with col1:
    if st.button("Capture Camera 0", use_container_width=True):
        capture_image(0)
with col2:
    if st.button("Capture Camera 1", use_container_width=True):
        capture_image(1)

st.markdown("---")

# --- LED Control ---
st.subheader("💡 LED Control")

col3, col4, col5 = st.columns(3)

with col3:
    if st.button("LEDs ON", use_container_width=True):
        control_leds('ON') # <-- Call the new function
with col4:
    if st.button("LEDs OFF", use_container_width=True):
        control_leds('OFF') # <-- Call the new function
with col5:
    if st.button("Test Pattern", use_container_width=True):
        control_leds('TEST') # <-- Call the new function