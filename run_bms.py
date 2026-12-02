import subprocess
import os
import time
import sys

def launch():
    
    venv_streamlit = os.path.join(".venv", "Scripts", "streamlit.exe")
    
    if not os.path.exists(venv_streamlit):
        print("❌ Error: Virtual environment (.venv) not found!")
        return

    
    cmd = [venv_streamlit, "run", "bms_web.py", "--server.headless", "false"]
    
    print("🚀 Resetting COM Ports and Launching Web Dashboard...")
    
    try:
        
        subprocess.run(cmd, check=True)
    except KeyboardInterrupt:
        print("\n👋 Dashboard stopped by user.")
    except Exception as e:
        print(f"❌ Failed to launch: {e}")

if __name__ == "__main__":
    launch()