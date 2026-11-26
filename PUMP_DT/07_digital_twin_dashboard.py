import os
import time
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 1. Page Configuration
st.set_page_config(
    page_title="HydroTwin | Centrifugal Pump Digital Twin",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Industrial Enterprise CSS with Instant Hover Tooltips (Zero Emojis)
st.markdown("""
<style>
    .main {
        background-color: #0b0f19;
    }
    .stMetric {
        background-color: #111827;
        border: 1px solid #1f2937;
        padding: 16px 20px;
        border-radius: 8px;
        transition: border-color 0.2s ease;
    }
    .stMetric:hover {
        border-color: #0284c7;
    }
    .header-container {
        background-color: #111827;
        padding: 24px 28px;
        border-radius: 8px;
        border-left: 4px solid #0284c7;
        border-top: 1px solid #1f2937;
        border-right: 1px solid #1f2937;
        border-bottom: 1px solid #1f2937;
        margin-bottom: 24px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .header-title {
        color: #f9fafb;
        font-size: 24px;
        font-weight: 600;
        letter-spacing: -0.5px;
        margin: 0;
    }
    .header-subtitle {
        color: #9ca3af;
        font-size: 13px;
        margin-top: 6px;
        font-family: monospace;
    }
    .telemetry-badge {
        background-color: #0f172a;
        border: 1px solid #334155;
        color: #38bdf8;
        padding: 10px 16px;
        border-radius: 6px;
        font-family: monospace;
        font-size: 13px;
        text-align: right;
    }
    .status-banner {
        padding: 16px;
        border-radius: 6px;
        text-align: left;
        font-weight: 600;
        font-size: 14px;
        letter-spacing: 0.5px;
        margin-top: 12px;
        font-family: monospace;
        line-height: 1.6;
    }
    .cad-frame {
        background-color: #111827;
        border: 1px solid #1f2937;
        border-radius: 8px;
        padding: 12px;
        margin-top: 8px;
    }

    /* Instant Custom CSS Tooltip Styling (Opens Downward via top: 135%) */
    .tooltip-wrapper {
        position: relative;
        display: inline-block;
        cursor: help;
    }
    .tooltip-trigger {
        color: #e5e7eb;
        font-size: 14px;
        font-weight: 600;
        letter-spacing: 0.8px;
        border-bottom: 1px dashed #38bdf8;
        padding-bottom: 3px;
    }
    .tooltip-info-tag {
        background-color: #1e293b;
        color: #38bdf8;
        font-size: 11px;
        padding: 2px 6px;
        border-radius: 4px;
        margin-left: 6px;
        border: 1px solid #334155;
        font-family: monospace;
    }
    .tooltip-box {
        visibility: hidden;
        opacity: 0;
        width: 340px;
        background-color: #1e293b;
        color: #f1f5f9;
        text-align: left;
        border-radius: 8px;
        padding: 12px 14px;
        position: absolute;
        z-index: 9999;
        top: 135%;
        left: 0;
        border: 1px solid #0284c7;
        box-shadow: 0 10px 25px rgba(0, 0, 0, 0.6);
        font-size: 12.5px;
        line-height: 1.5;
        font-weight: normal;
        transition: opacity 0.15s ease-in-out;
        pointer-events: none;
    }
    .tooltip-wrapper:hover .tooltip-box {
        visibility: visible;
        opacity: 1;
    }
</style>
""", unsafe_allow_html=True)

# 3. Load Prepared Dataset (Preserving Original Recorded Timestamps)
@st.cache_data
def load_data():
    csv_path = os.path.join(BASE_DIR, 'pump_A_ml_anomalies.csv')
    df = pd.read_csv(csv_path)
    df['Timestamp'] = pd.to_datetime(df['Timestamp'], utc=True).dt.tz_localize(None)
    df = df.sort_values('Timestamp').reset_index(drop=True)
    return df

df = load_data()

# Sensor Metadata Dictionary
PUMP_SENSOR_INFO = {
    'A_Pres.PV': {
        'name': 'Discharge Pressure (A_Pres.PV)',
        'unit': 'bar',
        'desc': 'Fluid pressure at the pump outlet. Sudden drops indicate cavitation, impeller wear, or valve blockage.'
    },
    'A_ACR_Pmp.SV': {
        'name': 'Pump Vibration (A_ACR_Pmp.SV)',
        'unit': 'm/s²',
        'desc': 'Mechanical vibration amplitude on the pump housing. Spikes indicate bearing fatigue, shaft misalignment, or rotor imbalance.'
    },
    'A_Temp.PV': {
        'name': 'Motor Temperature (A_Temp.PV)',
        'unit': '°C',
        'desc': 'Operating temperature of the drive motor. Sustained rises indicate lubrication breakdown or electrical overload.'
    },
    'Health_Index': {
        'name': 'Pump Health Index (PHI)',
        'unit': '%',
        'desc': 'Composite asset health score (0–100%) derived from multi-sensor telemetry and anomaly severity.'
    }
}

# 4. Sidebar Controls & Reliable Play/Stop State Machine
with st.sidebar:
    st.markdown("### SYSTEM PARAMETERS")
    st.markdown("---")

    selected_state = st.multiselect(
        "Operational State Filter",
        options=df['Operational_State'].unique(),
        default=df['Operational_State'].unique(),
        help="Filter recorded sensor logs by machine operating regime."
    )

    filtered_df = df[df['Operational_State'].isin(selected_state)].reset_index(drop=True)
    if filtered_df.empty:
        st.warning("Select at least one operational state to display telemetry.")
        st.stop()

    max_idx = len(filtered_df) - 1

    # Initialize session state cleanly
    if 'pump_idx' not in st.session_state:
        st.session_state.pump_idx = max_idx
    if 'pump_playing' not in st.session_state:
        st.session_state.pump_playing = False
    if st.session_state.pump_idx > max_idx:
        st.session_state.pump_idx = max_idx
        st.session_state.pump_playing = False

    st.markdown("### HISTORICAL TIMELINE PLAYBACK")

    b1, b2, b3 = st.columns(3)
    
    # Rewind Button
    if b1.button("-10 Pts", help="Step backward 10 recorded timestamps."):
        st.session_state.pump_playing = False
        st.session_state.pump_idx = max(0, st.session_state.pump_idx - 10)
        st.rerun()

    # Play / Stop Toggle Button (Immediate Rerun to guarantee instant stop)
    btn_label = "Stop" if st.session_state.pump_playing else "Play"
    if b2.button(btn_label, help="Start or immediately stop sequential playback of recorded pump timestamps."):
        st.session_state.pump_playing = not st.session_state.pump_playing
        # If user hits Play while already at the very end, restart from beginning (index 0)
        if st.session_state.pump_playing and st.session_state.pump_idx >= max_idx:
            st.session_state.pump_idx = 0
        st.rerun()

    # Fast-Forward Button
    if b3.button("+10 Pts", help="Step forward 10 recorded timestamps."):
        st.session_state.pump_playing = False
        st.session_state.pump_idx = min(max_idx, st.session_state.pump_idx + 10)
        st.rerun()

    # Synced Slider
    def on_slider_change():
        st.session_state.pump_playing = False
        st.session_state.pump_idx = st.session_state.pump_slider_widget

    sample_index = st.slider(
        "Recorded Sample Index",
        min_value=0,
        max_value=max_idx,
        value=st.session_state.pump_idx,
        step=1,
        key="pump_slider_widget",
        on_change=on_slider_change,
        help="Scrub through actual historical sensor timestamps recorded in the pump dataset."
    )

    sim_speed = st.select_slider(
        "Playback Interval (sec)",
        options=[0.5, 1.0, 1.5, 2.0],
        value=1.0,
        help="Delay in seconds between each recorded timestamp during playback."
    )

    st.markdown("---")
    with st.expander("Sensor Glossary & Guide"):
        for code, info in PUMP_SENSOR_INFO.items():
            st.markdown(f"**{info['name']}** (`{info['unit']}`)")
            st.caption(info['desc'])

    st.markdown("---")
    st.caption("ASSET: CENTRIFUGAL PUMP-A | TWIN: 3D CAD + ML ANOMALY ENGINE")

current_row = filtered_df.iloc[st.session_state.pump_idx]
current_time_str = current_row['Timestamp'].strftime("%Y-%m-%d %H:%M:%S")
mode_label = "PLAYBACK: ACTIVE STREAM" if st.session_state.pump_playing else "PLAYBACK: PAUSED / INSPECT"

# 5. Header Banner with Instant Hover Tooltips
st.markdown(f"""
<div class="header-container">
    <div class="tooltip-wrapper">
        <p class="header-title">HydroTwin | Centrifugal Pump Prognostics & Digital Twin <span class="tooltip-info-tag">?</span></p>
        <p class="header-subtitle">ASSET: CENTRIFUGAL PUMP-A | STATE: {str(current_row['Operational_State']).upper()} | 3D CAD & ML TELEMETRY</p>
        <div class="tooltip-box">
            <b>Digital Twin Overview:</b><br>
            Real-time condition monitoring system synchronizing physical sensor telemetry (pressure, vibration, temperature) with a 3D CAD asset model and ML anomaly detection.
        </div>
    </div>
    <div class="tooltip-wrapper">
        <div class="telemetry-badge">
            {mode_label}<br>RECORDED LOG: {current_time_str}
        </div>
        <div class="tooltip-box" style="left: auto; right: 0;">
            <b>Recorded Sensor Timestamp:</b><br>
            Displays the actual historical date and time recorded by the pump SCADA/PLC sensors for sample #{st.session_state.pump_idx}.
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# 6. Top KPI Metrics Row
hi_value = current_row['Health_Index']
hi_status = str(current_row['Health_Status']).upper()
is_anomaly = int(current_row['Is_Anomaly']) == 1

kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)

kpi1.metric(
    "Discharge Pressure",
    f"{current_row['A_Pres.PV']:.2f} bar",
    help="Outlet fluid pressure (A_Pres.PV). Drops or oscillations indicate cavitation or hydraulic losses."
)
kpi2.metric(
    "Pump Vibration",
    f"{current_row['A_ACR_Pmp.SV']:.2f} m/s²",
    help="RMS mechanical vibration (A_ACR_Pmp.SV). Elevated readings indicate bearing wear or shaft misalignment."
)
kpi3.metric(
    "Motor Temperature",
    f"{current_row['A_Temp.PV']:.1f} °C",
    help="Drive motor casing temperature (A_Temp.PV). Monitors thermal stress and cooling efficiency."
)

if hi_status == 'HEALTHY':
    kpi4.metric("Health Index (PHI)", f"{hi_value:.1f}%", delta="NOMINAL", delta_color="normal", help="Overall Pump Health Index (0–100%).")
elif hi_status == 'WARNING':
    kpi4.metric("Health Index (PHI)", f"{hi_value:.1f}%", delta="ADVISORY", delta_color="off", help="Overall Pump Health Index (0–100%).")
else:
    kpi4.metric("Health Index (PHI)", f"{hi_value:.1f}%", delta="CRITICAL", delta_color="inverse", help="Overall Pump Health Index (0–100%).")

kpi5.metric(
    "ML Anomaly Status",
    "ANOMALY DETECTED" if is_anomaly else "NOMINAL",
    delta="ALERT" if is_anomaly else "STABLE",
    delta_color="inverse" if is_anomaly else "normal",
    help="Unsupervised ML anomaly detector output flagging abnormal multi-sensor patterns."
)

st.markdown("<br>", unsafe_allow_html=True)

# 7. Main Dashboard Grid
col_charts, col_cad_maint = st.columns([2.1, 1])

with col_charts:
    st.markdown("""
    <div class="tooltip-wrapper">
        <span class="tooltip-trigger">MULTI-SENSOR TELEMETRY & ANOMALY DETECTION <span class="tooltip-info-tag">?</span></span>
        <div class="tooltip-box" style="width: 400px;">
            <b>How to Read These Trends:</b><br>
            • <b>Top Panel:</b> Discharge pressure over actual recorded timestamps with red markers indicating ML-detected anomalies.<br>
            • <b>Bottom Panel:</b> Pump Health Index (%) vs. scaled vibration intensity.<br>
            • <b>Yellow Dashed Line:</b> Indicates the currently selected timestamp.
        </div>
    </div>
    """, unsafe_allow_html=True)

    fig_combined = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.08,
        subplot_titles=("Discharge Pressure (bar) & ML Anomaly Events", "Pump Health Index (%) vs. Vibration Trend")
    )

    fig_combined.add_trace(
        go.Scatter(
            x=filtered_df['Timestamp'],
            y=filtered_df['A_Pres.PV'],
            mode='lines',
            name='Discharge Pressure (bar)',
            hovertemplate="<b>Pressure:</b> %{y:.2f} bar<br>Timestamp: %{x}<extra></extra>",
            line=dict(color='#0284c7', width=1.8),
            fill='tozeroy',
            fillcolor='rgba(2, 132, 199, 0.07)'
        ),
        row=1, col=1
    )

    anomalies = filtered_df[filtered_df['Is_Anomaly'] == 1]
    fig_combined.add_trace(
        go.Scatter(
            x=anomalies['Timestamp'],
            y=anomalies['A_Pres.PV'],
            mode='markers',
            name='ML Anomaly Event',
            hovertemplate="<b>ANOMALY DETECTED</b><br>Pressure: %{y:.2f} bar<br>Timestamp: %{x}<extra></extra>",
            marker=dict(color='#ef4444', size=8, symbol='x')
        ),
        row=1, col=1
    )

    fig_combined.add_trace(
        go.Scatter(
            x=filtered_df['Timestamp'],
            y=filtered_df['Health_Index'],
            mode='lines',
            name='Health Index (%)',
            hovertemplate="<b>Health Index:</b> %{y:.1f}%<br>Timestamp: %{x}<extra></extra>",
            line=dict(color='#10b981', width=2)
        ),
        row=2, col=1
    )

    fig_combined.add_trace(
        go.Scatter(
            x=filtered_df['Timestamp'],
            y=filtered_df['A_ACR_Pmp.SV'] * 10,
            mode='lines',
            name='Vibration Scaled (x10)',
            hovertemplate="<b>Vibration (x10):</b> %{y:.2f}<br>Timestamp: %{x}<extra></extra>",
            line=dict(color='#f59e0b', width=1.5, dash='dot')
        ),
        row=2, col=1
    )

    fig_combined.add_vline(x=current_row['Timestamp'], line_width=1.5, line_dash="dash", line_color="#fbbf24")

    fig_combined.update_yaxes(title_text="Pressure (bar)", gridcolor="#1f2937", row=1, col=1)
    fig_combined.update_yaxes(title_text="PHI (%) / Vib", gridcolor="#1f2937", row=2, col=1)
    fig_combined.update_xaxes(title_text="Recorded Sensor Timeline", gridcolor="#1f2937", row=2, col=1)

    fig_combined.update_layout(
        height=540,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#0f172a",
        font=dict(color="#9ca3af", size=12),
        hovermode="closest",
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=1.03, xanchor="right", x=1),
        margin=dict(l=10, r=10, t=45, b=10)
    )
    st.plotly_chart(fig_combined, use_container_width=True)

with col_cad_maint:
    st.markdown("""
    <div class="tooltip-wrapper">
        <span class="tooltip-trigger">3D DIGITAL TWIN VISUALIZATION <span class="tooltip-info-tag">?</span></span>
        <div class="tooltip-box" style="left: auto; right: 0;">
            <b>3D CAD State Synchronization:</b><br>
            Automatically switches between nominal and thermal/vibration stress CAD renders based on real-time ML anomaly flags and health thresholds.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="cad-frame">', unsafe_allow_html=True)
    if is_anomaly or hi_status == 'CRITICAL':
        img_upper = os.path.join(BASE_DIR, 'pump_critical.PNG')
        img_lower = os.path.join(BASE_DIR, 'pump_critical.png')
        img_path = img_upper if os.path.exists(img_upper) else img_lower
        if os.path.exists(img_path):
            st.image(img_path, caption="3D TWIN STATE: CRITICAL THERMAL / VIBRATION STRESS", use_container_width=True)
        else:
            st.error("3D RENDER MISSING: CRITICAL STATE ACTIVE")
    else:
        img_upper = os.path.join(BASE_DIR, 'pump_healthy.PNG')
        img_lower = os.path.join(BASE_DIR, 'pump_healthy.png')
        img_path = img_upper if os.path.exists(img_upper) else img_lower
        if os.path.exists(img_path):
            st.image(img_path, caption="3D TWIN STATE: NOMINAL OPERATIONAL BASELINE", use_container_width=True)
        else:
            st.success("3D RENDER MISSING: NOMINAL STATE ACTIVE")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""
    <div class="tooltip-wrapper">
        <span class="tooltip-trigger">MAINTENANCE DECISION SUPPORT <span class="tooltip-info-tag">?</span></span>
        <div class="tooltip-box" style="left: auto; right: 0;">
            <b>Automated Diagnostic Protocol:</b><br>
            Provides actionable engineering inspection checklists triggered by anomaly detection and health degradation thresholds.
        </div>
    </div>
    """, unsafe_allow_html=True)

    if is_anomaly or hi_status == 'CRITICAL':
        st.markdown("""
        <div class="tooltip-wrapper" style="width: 100%;">
            <div class="status-banner" style="background-color: rgba(220, 38, 38, 0.15); border: 1px solid #dc2626; color: #fca5a5;">
                STATUS: CRITICAL ANOMALY<br>
                <span style="font-size:12px; font-weight:normal;">
                • Inspect discharge valve & mechanical seals.<br>
                • Check shaft alignment & bearing vibration.<br>
                • Verify drive motor cooling fins.
                </span>
            </div>
            <div class="tooltip-box" style="left: auto; right: 0; width: 100%;">
                <b>Action Protocol (Critical):</b><br>
                Triggered when ML anomaly flag is active or Health Index drops into the critical threshold. Immediate mechanical inspection recommended.
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="tooltip-wrapper" style="width: 100%;">
            <div class="status-banner" style="background-color: rgba(5, 150, 105, 0.15); border: 1px solid #059669; color: #6ee7b7;">
                STATUS: NOMINAL<br>
                <span style="font-size:12px; font-weight:normal;">All hydraulic and mechanical parameters operating safely within baseline limits.</span>
            </div>
            <div class="tooltip-box" style="left: auto; right: 0; width: 100%;">
                <b>Action Protocol (Nominal):</b><br>
                Pressure, vibration, and temperature readings are within normal operating envelopes. No maintenance intervention required.
            </div>
        </div>
        """, unsafe_allow_html=True)

# 8. Controlled Playback Loop (Stops immediately when Stop button is clicked)
if st.session_state.pump_playing:
    if st.session_state.pump_idx < max_idx:
        time.sleep(sim_speed)
        # Re-check flag right after sleep before advancing
        if st.session_state.pump_playing:
            st.session_state.pump_idx += 1
            st.rerun()
    else:
        st.session_state.pump_playing = False
        st.rerun()
