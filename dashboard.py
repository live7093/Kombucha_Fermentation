import os
import subprocess
from datetime import datetime
import streamlit as st
import time
import board
import neopixel

# --- Project Configuration ---
# NOTE: This path MUST be correct for your Pi user
PROJECT_DIR = "/home/schmiru/Kombucha_Fermentation" 
DATA_DIR = os.path.join(PROJECT_DIR, "data")
CAMERA_EXE = "rpicam-still" 

# --- LED Configuration ---
LED_COUNT = 70       # <<< IMPORTANT: Update this to the actual number of LEDs in your strip
LED_PIN = board.D18  # GPIO 18, Pin 12 on the RPi header
LED_BRIGHTNESS = 0.5 

# Initialize NeoPixel strip globally
# This relies on the pi being rebooted after python3-dev install to correctly allocate hardware
try:
    pixels = neopixel.NeoPixel(
        LED_PIN, LED_COUNT, brightness=LED_BRIGHTNESS, auto_write=False
    )
except RuntimeError as e:
    st.session_state['led_status'] = f"LED ERROR: {e}. Check wiring and run with Gunicorn/sudo."
    pixels = None 

# Ensure the data directory exists
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

# --- Camera Function (Modified for Streamlit) ---
def capture_image(camera_index):
    """Executes the rpicam-still command."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_name = f"cam{camera_index}_{timestamp}.jpg"
    full_path = os.path.join(DATA_DIR, file_name)
    
    command = [CAMERA_EXE, "--camera", str(camera_index), "-o", full_path, "--timeout", "1000"]

    try:
        subprocess.run(command, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        st.session_state['status'] = f"✅ Success! Captured: {file_name} from Camera {camera_index}"
    except subprocess.CalledProcessError as e:
        st.session_state['status'] = f"❌ ERROR capturing cam{camera_index}. Output: {e.stderr.decode()}"
    except FileNotFoundError:
        st.session_state['status'] = f"❌ CRITICAL ERROR: Camera executable '{CAMERA_EXE}' not found."


# --- LED Control Function ---
def control_leds(action):
    if pixels is None:
        st.session_state['status'] = st.session_state['led_status']
        return

    if action == 'ON':
        pixels.fill((255, 255, 255)) # Set all to white
        pixels.show()
        st.session_state['status'] = "💡 LEDs turned ON (White)."
        
    elif action == 'OFF':
        pixels.fill((0, 0, 0)) # Set all to black (off)
        pixels.show()
        st.session_state['status'] = "⚫ LEDs turned OFF."
        
    elif action == 'TEST':
        # Simple test: flash Red, Green, Blue
        pixels.fill((255, 0, 0)); pixels.show(); time.sleep(0.5)
        pixels.fill((0, 255, 0)); pixels.show(); time.sleep(0.5)
        pixels.fill((0, 0, 255)); pixels.show(); time.sleep(0.5)
        pixels.fill((0, 0, 0)); pixels.show()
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
        control_leds('ON')
with col4:
    if st.button("LEDs OFF", use_container_width=True):
        control_leds('OFF')
with col5:
    if st.button("Test Pattern", use_container_width=True):
        control_leds('TEST')