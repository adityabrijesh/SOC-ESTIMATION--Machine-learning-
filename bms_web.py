import streamlit as st
import serial
import pandas as pd
import joblib
import time
import plotly.graph_objects as go
from collections import deque

# --- CONFIGURATION ---
COM_PORT = 'COM10'
BAUD_RATE = 115200
MAX_POINTS = 100 

# Page Config
st.set_page_config(page_title="BMS ML Dashboard", layout="wide", page_icon="🔋")

# Custom CSS for the high-tech look
st.markdown("""
    <style>
    .main { background-color: #0e1117; }
    div[data-testid="stMetricValue"] { font-family: 'Courier New', monospace; color: #00ffcc; font-size: 42px; }
    div[data-testid="stMetricLabel"] { color: #aaaaaa; font-size: 16px; font-weight: bold; }
    </style>
    """, unsafe_allow_html=True)

# --- INITIALIZE RESOURCES ---
@st.cache_resource
def load_resources():
    try:
        model = joblib.load('soc_model.pkl')
    except:
        model = None
    try:
        ser = serial.Serial(COM_PORT, BAUD_RATE, timeout=0.1)
    except:
        ser = None
    return model, ser

model, ser = load_resources()

# --- DATA STORAGE (Ensures history is kept across reruns) ---
if 'v_history' not in st.session_state:
    st.session_state.v_history = deque(maxlen=5)
    st.session_state.plot_df = pd.DataFrame(columns=['Time', 'SoC'])
    st.session_state.start_time = time.time()

# --- UI LAYOUT ---
st.title("🔋 Live Data")

if not ser:
    st.error(f"❌ Connection Error: ESP32 not found on {COM_PORT}. Check USB and close Serial Monitor.")
    st.stop()

# Metric Readouts
col1, col2, col3, col4 = st.columns(4)
v_metric = col1.empty()
i_metric = col2.empty()
t_metric = col3.empty()
soc_metric = col4.empty()

st.markdown("---")
st.subheader("Machine Learning SoC Prediction Trend")
chart_placeholder = st.empty()

def get_voltage_soc(v):
    # 12.6V = 100%, 9.0V = 0%
    val = ((v - 9.0) / (12.6 - 9.0)) * 100
    return max(0.0, min(100.0, val))

# --- LIVE LOOP ---
while True:
    if ser and ser.in_waiting > 0:
        try:
            line = ser.readline().decode('utf-8').strip()
            parts = line.split(',')
            
            if len(parts) >= 3:
                v = float(parts[0])
                i = float(parts[1])
                t = float(parts[2])

                # 1. Feature Engineering
                st.session_state.v_history.append(v)
                v_smooth = sum(st.session_state.v_history) / len(st.session_state.v_history)
                
                # 2. SoC Prediction
                if model:
                    input_data = pd.DataFrame([[v, v_smooth, i, t]], 
                                            columns=['Voltage_measured', 'V_smooth', 'Current_measured', 'Temperature_measured'])
                    pred = float(model.predict(input_data)[0])
                    # Fix for ML inaccuracy at specific voltages
                    final_soc = get_voltage_soc(v) if (pred < 5.0 and v > 10.0) else pred
                else:
                    final_soc = get_voltage_soc(v)

                # 3. Update Text Metrics
                v_metric.metric("VOLTAGE", f"{v:.2f} V")
                i_metric.metric("CURRENT", f"{i:.0f} mA")
                t_metric.metric("TEMPERATURE", f"{t:.1f} °C")
                soc_metric.metric("PREDICTED SoC", f"{final_soc:.1f} %")

                # 4. Append Data to History
                now = time.time() - st.session_state.start_time
                new_row = pd.DataFrame({'Time': [now], 'SoC': [final_soc]})
                st.session_state.plot_df = pd.concat([st.session_state.plot_df, new_row], ignore_index=True).tail(MAX_POINTS)

                # 5. Render Continuous Graph
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=st.session_state.plot_df['Time'], 
                    y=st.session_state.plot_df['SoC'],
                    mode='lines',
                    line=dict(color='#00ffcc', width=4),
                    fill='tozeroy',
                    fillcolor='rgba(0, 255, 204, 0.1)'
                ))
                
                fig.update_layout(
                    template="plotly_dark", 
                    height=450,
                    margin=dict(l=10, r=10, t=10, b=10),
                    yaxis=dict(range=[-5, 105], title="SoC %", gridcolor="#222"),
                    xaxis=dict(title="Seconds Run", gridcolor="#222")
                )
                
                # Use selection parameter to avoid DeprecationWarning
                chart_placeholder.plotly_chart(fig, use_container_width=True, key=f"bms_chart_{int(now)}")

        except Exception as e:
            pass # Ignore serial packet glitches
            
    time.sleep(0.1)