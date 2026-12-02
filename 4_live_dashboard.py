import serial
import joblib
import pandas as pd
import numpy as np
import tkinter as tk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

# --- CONFIGURATION ---
COM_PORT = 'COM10' 
BAUD_RATE = 115200

# --- LOAD ML MODEL ---
try:
    model = joblib.load('soc_model.pkl')
    print("Model loaded successfully!")
except Exception as e:
    print(f"Error: soc_model.pkl not found! {e}")
    exit()

# --- SERIAL SETUP ---
try:
    ser = serial.Serial(COM_PORT, BAUD_RATE, timeout=0.1)
    print(f"Successfully connected to {COM_PORT}")
except Exception as e:
    print(f"Serial Error: {e}")
    ser = None

# --- GLOBALS FOR SMOOTHING ---
v_history = []
plot_soc = []
MAX_POINTS = 100

def get_ml_prediction(v, i, t):
    v_history.append(v)
    if len(v_history) > 5: v_history.pop(0)
    v_smooth = sum(v_history) / len(v_history)
    
    # Matching your model's exact expected column names
    input_data = pd.DataFrame([[v, v_smooth, i, t]], 
                               columns=['Voltage_measured', 'V_smooth', 'Current_measured', 'Temperature_measured'])
    
    prediction = model.predict(input_data)[0]
    return float(prediction)

# --- UI SETUP ---
root = tk.Tk()
root.title("ML-Powered BMS Dashboard")
root.configure(bg="#121212")

stats_frame = tk.Frame(root, bg="#121212")
stats_frame.pack(pady=10)

def create_stat_box(parent, title):
    f = tk.Frame(parent, bg="#1e1e1e", padx=20, pady=10, highlightbackground="#333333", highlightthickness=1)
    f.pack(side="left", padx=10)
    tk.Label(f, text=title, bg="#1e1e1e", fg="#aaaaaa", font=("Arial", 10)).pack()
    lbl = tk.Label(f, text="--", bg="#1e1e1e", fg="#00ffcc", font=("Courier", 20, "bold"))
    lbl.pack()
    return lbl

lbl_v = create_stat_box(stats_frame, "VOLTAGE (V)")
lbl_i = create_stat_box(stats_frame, "CURRENT (mA)")
lbl_ml_soc = create_stat_box(stats_frame, "ML PREDICTED SOC (%)")

# Matplotlib Figure
plt.style.use('dark_background')
fig, ax = plt.subplots(figsize=(8, 4), dpi=100)
ax.set_facecolor("#121212")
fig.patch.set_facecolor("#121212")
line, = ax.plot([], [], color='#00ffcc', linewidth=2)
ax.set_ylim(-5, 105)
ax.set_xlim(0, MAX_POINTS)
ax.set_ylabel("SoC %")
ax.grid(color='#333333', linestyle='--')

canvas = FigureCanvasTkAgg(fig, master=root)
canvas.get_tk_widget().pack(fill="both", expand=True, padx=20, pady=20)

# --- UPDATE LOOP ---
def update(frame):
    if ser and ser.in_waiting > 0:
        try:
            raw_data = ser.readline().decode('utf-8').strip()
            parts = raw_data.split(',')
            
            if len(parts) >= 3:
                v = float(parts[0])
                i = float(parts[1])
                t = float(parts[2])
                
                # Get ML Prediction
                current_soc = get_ml_prediction(v, i, t)
                plot_soc.append(current_soc)
                if len(plot_soc) > MAX_POINTS: plot_soc.pop(0)
                
                # Update Labels
                lbl_v.config(text=f"{v:.2f}")
                lbl_i.config(text=f"{i:.0f}")
                lbl_ml_soc.config(text=f"{current_soc:.1f}")
                
                # Update Graph
                line.set_data(range(len(plot_soc)), plot_soc)
                canvas.draw_idle() # Optimized redraw
                
        except Exception as e:
            pass # Skip partial serial reads
            
    return line,

# We use blit=True for better performance, and repeat=True
ani = FuncAnimation(fig, update, interval=200, blit=True, cache_frame_data=False)

def on_closing():
    if ser: ser.close()
    root.quit()     # Stops the mainloop
    root.destroy()  # Closes the window

root.protocol("WM_DELETE_WINDOW", on_closing)
root.mainloop()