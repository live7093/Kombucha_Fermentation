import streamlit as st
import threading
import time

# Import functions and configurations from the worker script
from capturing import (
    automatic_capture_loop, 
    control_leds, 
    capture_image, # <-- ADDED for manual control
    LED_INIT_STATUS, 
    PROJECT_DIR, 
    DATA_DIR
) 

# --- Global Thread Controller ---
# Use a mutable list [True/False] to safely pass the running flag to the thread
if 'capture_running_flag' not in st.session_state:
    st.session_state['capture_running_flag'] = [False]
if 'capture_thread' not in st.session_state:
    st.session_state['capture_thread'] = None
if 'interval_minutes' not in st.session_state:
    st.session_state['interval_minutes'] = 30 # Default to 30 minutes


# --- Thread Management Functions ---

def start_capture():
    """Initializes and starts the background capture thread."""
    if st.session_state['capture_thread'] is None or not st.session_state['capture_thread'].is_alive():
        
        # 1. Set the shared flag to True
        st.session_state['capture_running_flag'][0] = True
        
        # 2. Create and start the thread
        thread = threading.Thread(
            target=automatic_capture_loop, 
            args=(
                st.session_state['interval_minutes'], 
                st.session_state['capture_running_flag'], 
                st.session_state['log']
            ), 
            daemon=True
        )
        thread.start()
        
        st.session_state['capture_thread'] = thread
        status_msg = f"Automatic capture STARTED. Interval: {st.session_state['interval_minutes']} mins."
        st.session_state['status'] = status_msg
        st.session_state['log'].append(status_msg)
    else:
        st.session_state['status'] = "Automatic capture is already running."

def stop_capture():
    """Stops the background capture loop by setting the control flag."""
    if st.session_state['capture_running_flag'][0]:
        # Set the shared flag to False to stop the loop gracefully
        st.session_state['capture_running_flag'][0] = False
        
        status_msg = "Automatic capture STOPPING. Waiting for current cycle to finish..."
        st.session_state['status'] = status_msg
        st.session_state['log'].append(status_msg)
        
        # Ensure LEDs are off
        log_led_off = control_leds('OFF')
        st.session_state['log'].append(log_led_off)
    else:
        st.session_state['status'] = "Automatic capture is already stopped."
    
# --- Manual Control Functions ---

def manual_capture(camera_index):
    """Wrapper to handle manual capture, including LED toggle and status update."""
    st.session_state['log'].append("--- Manual Capture Request ---")
    
    # 1. Turn LEDs ON
    log_led_on = control_leds('ON')
    st.session_state['log'].append(log_led_on)
    time.sleep(1) # Wait for LED stability

    # 2. Capture Image
    log_capture = capture_image(camera_index)
    st.session_state['log'].append(log_capture)

    # 3. Turn LEDs OFF
    log_led_off = control_leds('OFF')
    st.session_state['log'].append(log_led_off)
    
    st.session_state['status'] = f"Manual capture finished for Camera {camera_index}."

def manual_control_leds(action):
    """Wrapper to handle manual LED control and status update."""
    log_msg = control_leds(action)
    st.session_state['log'].append(log_msg)
    st.session_state['status'] = f"LED action: {action}"
    
    # Rerun needed for time.sleep in the TEST pattern within control_leds
    if action == 'TEST':
        time.sleep(1.5) 
        st.rerun() 


# --- Streamlit Page Setup ---

# Initialize session state for UI updates
if 'status' not in st.session_state:
    st.session_state['status'] = "Scheduler Ready."
if 'log' not in st.session_state:
    st.session_state['log'] = []


# --- Thread Status Check and UI Rerun ---
# This block continuously updates the log and checks thread health
# This is a common pattern in Streamlit threading applications
if st.session_state['capture_running_flag'][0]:
    # Use an empty element to force a refresh every few seconds to update the log
    placeholder = st.empty()
    if time.time() % 3 < 1: # Check roughly every 3 seconds
        placeholder.empty()
        st.rerun()

st.set_page_config(layout="centered")
st.title("⏱️ Automated Kombucha Capture Scheduler")


# --- Automated Control Panel ---
st.subheader("1. Automatic Capture Schedule")

# Interval Input
is_running = st.session_state['capture_running_flag'][0]
new_interval = st.number_input(
    "Set Capture Interval (minutes)", 
    min_value=1, 
    max_value=1440, 
    value=st.session_state['interval_minutes'], 
    step=1,
    disabled=is_running # Disable interval change while running
)
if new_interval != st.session_state['interval_minutes']:
    st.session_state['interval_minutes'] = new_interval
    st.session_state['status'] = f"Interval updated to {new_interval} minutes."
    st.rerun() 

col1, col2 = st.columns(2)

with col1:
    if st.button("▶️ START Schedule", use_container_width=True, disabled=is_running):
        start_capture()
        st.rerun() 
with col2:
    if st.button("⏹️ STOP Schedule", use_container_width=True, disabled=not is_running):
        stop_capture()
        st.rerun() 
        
st.markdown("---")

# --- Manual Control Panel ---
st.subheader("2. Manual Hardware Control (Testing)")

# Camera Buttons
st.markdown("##### 📸 Manual Camera Capture")
col3, col4 = st.columns(2)
with col3:
    if st.button("Capture Camera 0 (Manual)", use_container_width=True, key="manual_cam0"):
        manual_capture(0)
        st.rerun() 
with col4:
    if st.button("Capture Camera 1 (Manual)", use_container_width=True, key="manual_cam1"):
        manual_capture(1)
        st.rerun() 

# LED Buttons
st.markdown("##### 💡 Manual LED Control")
col5, col6, col7 = st.columns(3)

with col5:
    if st.button("LEDs ON", use_container_width=True, key="led_on"):
        manual_control_leds('ON')
with col6:
    if st.button("LEDs OFF", use_container_width=True, key="led_off"):
        manual_control_leds('OFF')
with col7:
    if st.button("Test Pattern", use_container_width=True, key="led_test"):
        manual_control_leds('TEST')
        
st.markdown("---")

# --- Status and Log Display ---
st.subheader("3. Status & Log")
st.info(f"**Scheduler Status:** {st.session_state['status']}")
st.text(f"Interval: {st.session_state['interval_minutes']} minutes")
st.text(f"LED Hardware Status: {LED_INIT_STATUS}")
st.text(f"Data Path: {DATA_DIR}")
st.markdown("---")

st.subheader("Capture Log")
# Display log messages, showing the latest first
log_text = "\n".join(st.session_state['log'][-20:]) # Show last 20 messages
st.code(log_text, language='text')

# Check if the thread died unexpectedly
if st.session_state['capture_thread'] and not st.session_state['capture_thread'].is_alive() and is_running:
    st.session_state['capture_running_flag'][0] = False
    st.session_state['status'] = "⚠️ Capture thread died unexpectedly."
    st.rerun()