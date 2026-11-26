# HydroTwin - Centrifugal Pump Digital Twin

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://pump-digital-twin-abdelbasset.streamlit.app/)

A condition monitoring and predictive maintenance dashboard for an industrial centrifugal pump. This project links historical sensor data and anomaly detection with 3D CAD visual states built in SolidWorks.

**Live Demo:** [https://pump-digital-twin-abdelbasset.streamlit.app/](https://pump-digital-twin-abdelbasset.streamlit.app/)

## Overview

The goal of this project is to monitor pump operating conditions and catch early signs of mechanical or hydraulic faults (such as cavitation, bearing wear, or motor overheating). 

Main features:
- **Telemetry Monitoring:** Tracks discharge pressure (`A_Pres.PV`), pump housing vibration (`A_ACR_Pmp.SV`), and motor temperature (`A_Temp.PV`) across recorded timestamps.
- **Health Scoring:** Calculates a Pump Health Index (0–100%) to classify the pump state into Nominal, Warning, or Critical.
- **Anomaly Detection:** Uses an Isolation Forest model (`scikit-learn`) to flag unusual multi-sensor behavior without needing labeled failure logs.
- **3D Visual States:** Switches between normal and thermal/vibration stress renders from SolidWorks depending on the live health status.
- **Timeline Playback:** Includes playback controls (Play, Stop, Step, and timeline scrubbing) to inspect past fault events.

## Tech Stack

- **Python:** Pandas, Scikit-Learn
- **Dashboard & Plots:** Streamlit, Plotly
- **3D CAD:** SolidWorks

## Project Structure

```text
pump-digital-twin/
├── PUMP_DT/
│   ├── 07_digital_twin_dashboard.py   # Main Streamlit app
│   ├── pump_A_ml_anomalies.csv        # Sensor dataset with anomaly flags
│   ├── pump_healthy.PNG               # SolidWorks render (nominal state)
│   └── pump_critical.PNG              # SolidWorks render (critical state)
├── requirements.txt
└── README.md
```

## Running Locally

1. Clone the repository:
   ```bash
   git clone https://github.com/abdelbasset-portfolio/pump-digital-twin.git
   cd pump-digital-twin
   ```

2. Install the required packages:
   ```bash
   pip install -r requirements.txt
   ```

3. Start the dashboard:
   ```bash
   streamlit run PUMP_DT/07_digital_twin_dashboard.py
   ```
