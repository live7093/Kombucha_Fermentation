import os
import subprocess
from datetime import datetime
import streamlit as st
import time
#from Pi5Neo import Pi5Neo


# --- Project Configuration ---
# NOTE: This path MUST be correct for your Pi user
PROJECT_DIR = "/home/schmiru/Kombucha_Fermentation" 
DATA_DIR = os.path.join(PROJECT_DIR, "data")
CAMERA_EXE = "rpicam-still" 

# --- LED Configuration ---
LED_COUNT = 70       # <<< IMPORTANT: Update this to the actual number of LEDs in your strip
# NOTE: LED_PIN must be BCM GPIO number, 18 is GPIO.BCM 18, which is Pin 12
LED_PIN = 10         # GPIO 10!!!!
LED_FREQ_HZ = 800000 # LED signal frequency in hertz (800kHz)
LED_DMA = 10         # DMA channel to use (try 10)
LED_BRIGHTNESS = 127 # Set to 0 for darkest and 255 for brightest (max is 255) 
LED_INVERT = False   # True to invert the signal (when using NPN transistor level shift)
LED_CHANNEL = 0      # set to '1' for GPIOs 13, 19, 41, 45 or 53. 0 for 18 (PWM0)

# Initialize Pi5Neo strip globally
try:
    # Initialize Pi5Neo strip (using BCM 10 by default)
    pixels = Pi5Neo(LED_COUNT, pin=LED_PIN, brightness=int(LED_BRIGHTNESS * 255))
    st.session_state['led_status'] = "LEDs initialized with Pi5Neo (SPI)."
except Exception as e:
    st.session_state['led_status'] = f"LED ERROR: {e}. Check wiring, SPI enablement, and run with Gunicorn/sudo."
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

    # Pi5Neo uses fill((R, G, B)) and show() like neopixel, but requires RGB in range 0-255
    
    if action == 'ON':
        # White color
        pixels.fill((255, 255, 255)) 
        pixels.show()
        st.session_state['status'] = "💡 LEDs turned ON (White) via SPI."
        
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
        st.session_state['status'] = "🌈 LED Test Pattern run via SPI."
        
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