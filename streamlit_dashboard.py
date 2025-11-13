import os
import subprocess
from datetime import datetime
import streamlit as st

# --- Project Configuration ---
# NOTE: This path MUST be correct for your Pi user
PROJECT_DIR = "/home/schmiru/Kombucha_Fermentation" 
DATA_DIR = os.path.join(PROJECT_DIR, "data")
CAMERA_EXE = "rpicam-still"

# Ensure the data directory exists
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

# --- Function to Capture Image ---
def capture_image(camera_index):
    """Executes the rpicam-still command."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_name = f"cam{camera_index}_{timestamp}.jpg"
    full_path = os.path.join(DATA_DIR, file_name)
    
    command = [CAMERA_EXE, "--camera", str(camera_index), "-o", full_path, "--timeout", "1000"]

    try:
        # Check=True raises an error if the command fails
        subprocess.run(command, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        st.session_state['status'] = f"✅ Success! Captured: {file_name} from Camera {camera_index}"
    except subprocess.CalledProcessError as e:
        st.session_state['status'] = f"❌ ERROR capturing cam{camera_index}. Output: {e.stderr.decode()}"
    except FileNotFoundError:
        st.session_state['status'] = f"❌ CRITICAL ERROR: Camera executable '{CAMERA_EXE}' not found."

# --- Streamlit Page Setup ---

# Initialize status message
if 'status' not in st.session_state:
    st.session_state['status'] = "System Ready. (Install LED libraries next)"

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

# --- LED Control (Placeholder) ---
st.subheader("💡 LED Control (Setup Next)")

col3, col4, col5 = st.columns(3)

with col3:
    if st.button("LEDs ON", use_container_width=True):
        st.session_state['status'] = "💡 Turning LEDs ON (Logic required)"
        # Implement LED ON logic here
with col4:
    if st.button("LEDs OFF", use_container_width=True):
        st.session_state['status'] = "⚫ Turning LEDs OFF (Logic required)"
        # Implement LED OFF logic here
with col5:
    if st.button("Test Pattern", use_container_width=True):
        st.session_state['status'] = "🌈 Running LED Test Pattern (Logic required)"
        # Implement LED TEST logic here