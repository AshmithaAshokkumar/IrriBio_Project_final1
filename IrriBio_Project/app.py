import streamlit as st
import pandas as pd
import numpy as np
import pickle
import time

# -------------------------------
# Load trained model
# -------------------------------
try:
    model = pickle.load(open("irribio_model.pkl", "rb"))
    st.sidebar.success("✅ Model loaded successfully")
except Exception as e:
    st.sidebar.error(f"⚠️ Could not load model: {e}")
    model = None

# -------------------------------
# Page setup
# -------------------------------
st.set_page_config(page_title="IrriBio Smart Irrigation", layout="wide")
st.title("🌱 IrriBio – Smart Irrigation Simulator")
st.markdown("AI + IoT based irrigation using **Soil Moisture** & **Microbial CO₂** sensors.")

# -------------------------------
# Session state for dynamic data
# -------------------------------
if "data" not in st.session_state:
    st.session_state.data = pd.DataFrame(columns=["Time", "Soil", "Microbe", "Temp", "Pump"])

# -------------------------------
# Simulate live sensor data
# -------------------------------
with st.sidebar:
    st.header("⚙️ Simulation Controls")
    start_button = st.button("▶️ Start Simulation")
    stop_button = st.button("⏹ Stop Simulation")
    clear_button = st.button("🗑 Clear Data")

if clear_button:
    st.session_state.data = pd.DataFrame(columns=["Time", "Soil", "Microbe", "Temp", "Pump"])
    st.success("Cleared previous data")

# -------------------------------
# Main simulation loop
# -------------------------------
placeholder = st.empty()

if start_button:
    st.session_state.running = True
if stop_button:
    st.session_state.running = False

if "running" not in st.session_state:
    st.session_state.running = False

if st.session_state.running:
    for i in range(200):  # run for 200 cycles max
        # Generate fake sensor values
        soil = np.random.randint(10, 80)       # Soil moisture %
        microbe = np.random.randint(200, 900)  # Microbial CO₂ ppm
        temp = np.random.randint(20, 40)       # Temperature °C

        # Build DataFrame with exact names for model
        features = pd.DataFrame([[soil, microbe, temp]],
                                columns=["Soil_Moisture", "Microbial_CO2", "Temperature"])

        # Predict irrigation
        if model:
            try:
                pred = model.predict(features)[0]
            except Exception as e:
                st.error(f"Prediction error: {e}")
                pred = 0
        else:
            pred = 0

        # Fallback rule-based decision (safety)
        rule_decision = int((soil < 40) and (microbe > 500) and (temp > 25))

        # Final pump ON if either model or rule says so
        pump_on = bool(pred == 1 or rule_decision == 1)

        # Save to session
        new_row = pd.DataFrame([[time.strftime("%H:%M:%S"), soil, microbe, temp, int(pump_on)]],
                               columns=["Time", "Soil", "Microbe", "Temp", "Pump"])
        st.session_state.data = pd.concat([st.session_state.data, new_row], ignore_index=True)

        # -------------------------------
        # Display dashboard
        # -------------------------------
        with placeholder.container():
            col1, col2 = st.columns(2)

            with col1:
                st.subheader("📊 Sensor Readings")
                st.line_chart(st.session_state.data.set_index("Time")[["Soil", "Microbe", "Temp"]])

            with col2:
                st.subheader("🚰 Pump Status")
                if pump_on:
                    st.success("✅ Pump ON")
                    st.image("pump_on.png", caption="Pump Active", width=200)
                else:
                    st.info("❌ Pump OFF")
                    st.image("pump_off.png", caption="Pump Inactive", width=200)

                # Debug panel
                st.markdown("### 🔎 Debug Info")
                st.write("Model input:", features)
                st.write(f"Model Prediction: **{pred}**")
                st.write(f"Rule Decision: **{rule_decision}**")

            st.subheader("📋 Log Data")
            st.dataframe(st.session_state.data.tail(10))  # show last 10 rows

        time.sleep(1)  # wait 1 sec between cycles
