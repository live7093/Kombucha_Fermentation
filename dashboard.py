import os
import subprocess
from datetime import datetime
from flask import Flask, render_template, url_for

# --- Project Configuration ---
# NOTE: This path MUST be correct for your Pi user
PROJECT_DIR = "/home/schmiru/Kombucha_Fermentation" 
DATA_DIR = os.path.join(PROJECT_DIR, "data")
CAMERA_EXE = "rpicam-still" # The correct executable name

# Ensure the data directory exists
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

app = Flask(__name__)

# --- Function to Capture Image ---
def capture_image(camera_index, save_dir):
    """Executes the rpicam-still command."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_name = f"cam{camera_index}_{timestamp}.jpg"
    full_path = os.path.join(save_dir, file_name)
    
    # Use the correct rpicam-still command with a 1-second timeout
    command = [CAMERA_EXE, "--camera", str(camera_index), "-o", full_path, "--timeout", "1000"]

    try:
        # check=True raises an error if the command fails
        subprocess.run(command, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return f"✅ Success! Captured: {file_name} from Camera {camera_index}"
    except subprocess.CalledProcessError as e:
        return f"❌ ERROR capturing cam{camera_index}. Code: {e.returncode} Output: {e.stderr.decode()}"
    except FileNotFoundError:
        return f"❌ CRITICAL ERROR: Camera executable '{CAMERA_EXE}' not found."


# --- Web Routes ---

# 1. Main Dashboard Page
@app.route('/')
def index():
    # Pass status messages and DATA_DIR to the template
    return render_template('index.html', 
                           status_message="System Ready. (Activate LED libraries next)", 
                           DATA_DIR=DATA_DIR)

# 2. Capture Picture Endpoint
@app.route('/capture/<int:cam_id>')
def capture(cam_id):
    # Execute the capture function
    message = capture_image(cam_id, DATA_DIR)
    
    # Render the main page with a status message
    return render_template('index.html', status_message=message, DATA_DIR=DATA_DIR)

# 3. Control LED Endpoint (Placeholder - Logic to be added after installing neopixel)
@app.route('/led/<action>')
def led_control(action):
    # This will be replaced with actual LED control logic next
    
    if action == 'ON':
        message = "💡 Turning LEDs ON (Logic required)"
    elif action == 'OFF':
        message = "⚫ Turning LEDs OFF (Logic required)"
    elif action == 'TEST':
        message = "🌈 Running LED Test Pattern (Logic required)"
    else:
        message = f"❓ Unknown LED action: {action}"
    
    return render_template('index.html', status_message=message, DATA_DIR=DATA_DIR)


if __name__ == '__main__':
    # Run on all interfaces (0.0.0.0) so it's accessible from your Mac's browser
    app.run(host='0.0.0.0', port=5000)