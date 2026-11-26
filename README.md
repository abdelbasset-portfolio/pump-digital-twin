# HydroTwin: Industrial Centrifugal Pump Digital Twin & Anomaly Detection

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://pump-digital-twin-abdelbasset.streamlit.app/)

An end-to-end Digital Twin and condition monitoring system built with Python (`Scikit-Learn`), `Streamlit`, and `SolidWorks` to detect mechanical and hydraulic anomalies in an industrial centrifugal pump and synchronize live asset health with 3D CAD visual states.

**Live Application:** [https://pump-digital-twin-abdelbasset.streamlit.app/](https://pump-digital-twin-abdelbasset.streamlit.app/)

## Project Overview

Unplanned failures in rotating machinery—such as cavitation, bearing fatigue, and motor overheating—lead to costly operational downtime and equipment damage. HydroTwin analyzes multivariate time-series telemetry from industrial pump sensors (discharge pressure, housing vibration, and motor temperature) to evaluate real-time asset health and guide maintenance decisions.

## Core Capabilities

- **Unsupervised Anomaly Detection:** Isolation Forest model trained on multi-sensor operating baselines to automatically flag abnormal hydraulic or mechanical behavior without requiring pre-labeled failure logs.
- **Composite Pump Health Index (PHI):** Rule-based health scoring model (`0–100%`) that classifies operating conditions into Nominal (`HEALTHY`), Advisory (`WARNING`), and Critical (`CRITICAL`) regimes.
- **Interactive Command Center (HydroTwin):** A dark-themed, industrial-grade Streamlit dashboard featuring:
  - **Live Timeline Playback:** Play, pause, step backward (`-10 Pts`), or step forward (`+10 Pts`) through actual recorded SCADA/PLC sensor timestamps.
  - **3D SolidWorks Visual Synchronization:** Automatically switches between nominal baseline and critical thermal/vibration stress 3D CAD renders based on live anomaly flags and health thresholds.
  - **Multi-Sensor Degradation Telemetry:** Synchronized Plotly subplots (`shared_xaxes`) with physical sensor definitions, units, and instant hover tooltips.
  - **Automated Maintenance Decision Support:** Dynamic diagnostic banners providing targeted engineering inspection checklists during critical fault events.

## Repository Structure

```text
pump-digital-twin/
├── PUMP_DT/
│   ├── 07_digital_twin_dashboard.py   # Interactive HydroTwin Streamlit & Plotly web application
│   ├── pump_A_ml_anomalies.csv        # Processed telemetry dataset with PHI and ML anomaly labels
│   ├── pump_healthy.PNG               # SolidWorks 3D CAD render (Nominal operating state)
│   └── pump_critical.PNG              # SolidWorks 3D CAD render (Critical stress state)
├── requirements.txt                   # Lightweight Python dependencies for cloud deployment
└── README.md                          # Project documentation
```

## Model Architecture & Methodology

1. **Telemetry Ingestion & Feature Engineering:** Processes time-series logs for discharge pressure (`A_Pres.PV`), RMS pump housing vibration (`A_ACR_Pmp.SV`), and drive motor temperature (`A_Temp.PV`), filtering operational states and aligning timestamps.
2. **Health Scoring (PHI):** Evaluates sensor deviations against nominal operating envelopes to compute a continuous `0–100%` health metric alongside categorical status thresholds.
3. **Anomaly Detection (`Isolation Forest`):**
   - **Input Features:** Multivariate sensor vector combining pressure, vibration, and temperature readings.
   - **Detection Mechanism:** Isolates anomalous operating points via random recursive partitioning, outputting binary anomaly flags (`Is_Anomaly`) synchronized with visual alerts.
4. **3D CAD State Mapping:** Links real-time diagnostic outputs (`Is_Anomaly` and `Health_Status`) directly to pre-rendered SolidWorks assemblies for immediate visual fault localization.

## Quickstart & Local Execution

1. **Clone the Repository**
   ```bash
   git clone https://github.com/abdelbasset-portfolio/pump-digital-twin.git
   cd pump-digital-twin
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Launch the Interactive Dashboard**
   ```bash
   streamlit run PUMP_DT/07_digital_twin_dashboard.py
   ```

## System & Telemetry Reference

- **Monitored Asset:** Industrial Centrifugal Pump (`PUMP-A`) across multi-regime operating states.
- **Sensor Channels:** Discharge Pressure (`bar`), Mechanical Housing Vibration (`m/s²`), and Drive Motor Temperature (`°C`).
