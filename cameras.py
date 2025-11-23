# import os
# from datetime import datetime
# import subprocess
# import time

# # --- Configuration ---
# save_dir = "/home/schmiru/Raspi_Kombucha/data" # Edit this path as needed
# timestamp = datetime.now().strftime("%m-%d_%H-%M")

# # Define image file paths
# cam0_file = f"{save_dir}/cam0_{timestamp}.jpg"
# cam1_file = f"{save_dir}/cam1_{timestamp}.jpg"

# # Define common camera arguments
# # Set Full HD resolution (1920x1080)
# resolution_args = ["-w", "1920", "-h", "1080"] 
# # Set autofocus window to a 10%x10% square centered in the frame (450,450,100,100)
# focus_window_args = ["--autofocus-window", "450,450,100,100"] 
# # --- End Configuration ---


# # Capture cam0 -> rpicam-still with resolution and focus
# result0 = subprocess.run(
#     ["rpicam-still", 
#      "--camera", "0", 
#      *resolution_args,       
#      *focus_window_args,     
#      "-o", cam0_file], 
#     stdout=subprocess.PIPE, 
#     stderr=subprocess.PIPE
# )

# # Wait 25 seconds before capturing the next image
# time.sleep(25)  

# # Capture cam1 -> rpicam-still with resolution and focus
# result1 = subprocess.run(
#     ["rpicam-still", 
#      "--camera", "1", 
#      *resolution_args,       
#      *focus_window_args,     
#      "-o", cam1_file], 
#     stdout=subprocess.PIPE, 
#     stderr=subprocess.PIPE
# )


# # Check and report errors
# success = []
# if os.path.exists(cam0_file):
#     success.append("cam0")
# else:
#     # Print error message and stderr output if file is missing
#     print(f"Error: cam0 image not saved at {cam0_file}")
#     print("rpicam-still output:")
#     print(result0.stderr.decode())

# if os.path.exists(cam1_file):
#     success.append("cam1")
# else:
#     # Print error message and stderr output if file is missing
#     print(f"Error: cam1 image not saved at {cam1_file}")
#     print("rpicam-still output:")
#     print(result1.stderr.decode())

# # Print final result for dashboard/caller to parse (optional, can be removed if strictly no output is desired)
# print(f"Captured: {','.join(success)}")