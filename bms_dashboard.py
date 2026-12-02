import serial
import tkinter as tk
from tkinter import messagebox


COM_PORT = 'COM10' 
BAUD_RATE = 115200


try:
    
    ser = serial.Serial(COM_PORT, BAUD_RATE, timeout=0.1)
    print(f"Successfully connected to {COM_PORT}")
except Exception as e:
    print(f"ERROR: Could not open {COM_PORT}. Is it plugged in?")
    ser = None


root = tk.Tk()
root.title("Battery Management System - Live Dashboard")
root.geometry("600x400")
root.configure(bg="#1e1e1e") 


header = tk.Label(root, text="BMS LIVE TELEMETRY", font=("Helvetica", 24, "bold"), bg="#1e1e1e", fg="#00ffcc")
header.pack(pady=20)


data_frame = tk.Frame(root, bg="#1e1e1e")
data_frame.pack(pady=10)


def create_readout(parent, title, row, col):
    frame = tk.Frame(parent, bg="#2d2d2d", padx=20, pady=15, relief="flat")
    frame.grid(row=row, column=col, padx=15, pady=15, sticky="nsew")
    
    lbl_title = tk.Label(frame, text=title, font=("Helvetica", 12), bg="#2d2d2d", fg="#aaaaaa")
    lbl_title.pack()
    
    lbl_value = tk.Label(frame, text="--", font=("Courier", 28, "bold"), bg="#2d2d2d", fg="#ffffff")
    lbl_value.pack(pady=5)
    return lbl_value


lbl_voltage = create_readout(data_frame, "VOLTAGE (V)", 0, 0)
lbl_current = create_readout(data_frame, "CURRENT (mA)", 0, 1)
lbl_temp    = create_readout(data_frame, "TEMPERATURE (°C)", 1, 0)
lbl_soc     = create_readout(data_frame, "STATE OF CHARGE (%)", 1, 1)


def update_data():
    if ser and ser.in_waiting > 0:
        try:
            
            line = ser.readline().decode('utf-8').strip()
            
            
            data = line.split(',')
            
            if len(data) == 4:
                v, i, t, soc = data
                
                
                lbl_voltage.config(text=f"{float(v):.2f}")
                lbl_current.config(text=f"{float(i):.0f}")
                lbl_temp.config(text=f"{float(t):.1f}")
                lbl_soc.config(text=f"{float(soc):.0f}")
                
                
                if float(soc) < 20:
                    lbl_soc.config(fg="#ff4444") 
                else:
                    lbl_soc.config(fg="#00ff00") 
                    
        except Exception as e:
            pass 

    
    root.after(50, update_data)


root.after(50, update_data)


def on_closing():
    if ser:
        ser.close()
    root.destroy()

root.protocol("WM_DELETE_WINDOW", on_closing)


if __name__ == "__main__":
    if not ser:
        messagebox.showerror("Connection Error", f"Could not connect to {COM_PORT}.\nMake sure the Arduino Serial Monitor is CLOSED.")
    root.mainloop()