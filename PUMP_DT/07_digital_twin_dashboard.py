import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import os


BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Page Configuration
st.set_page_config(
    page_title="Centrifugal Pump Digital Twin",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom High-End Industrial CSS Styling
st.markdown("""
    <style>
    .main { background-color: #0E1117; }
    .stMetric {
        background-color: #1E222D;
        padding: 15px;
        border-radius: 10px;
        border: 1px solid #2B303C;
        box-shadow: 0px 4px 10px rgba(0,0,0,0.3);
    }
    div[data-testid="stMetricValue"] {
        font-size: 24px !important;
        font-weight: bold;
    }
    .status-card-healthy {
        background: linear-gradient(135deg, #1b4332 0%, #081c15 100%);
        border: 1px solid #2d6a4f;
        padding: 15px;
        border-radius: 10px;
        color: #72efdd;
    }
    .status-card-critical {
        background: linear-gradient(135deg, #641212 0%, #2b0909 100%);
        border: 1px solid #a71d2a;
        padding: 15px;
        border-radius: 10px;
        color: #ff9999;
    }
    </style>
""", unsafe_allow_html=True)

# Load Prepared Dataset using BASE_DIR
@st.cache_data
def load_data():
    csv_path = os.path.join(BASE_DIR, 'pump_A_ml_anomalies.csv')
    df = pd.read_csv(csv_path)
    df['Timestamp'] = pd.to_datetime(df['Timestamp'], utc=True).dt.tz_localize(None)
    return df

df = load_data()

# Header Section
st.title("⚙️ Industrial Centrifugal Pump A — Advanced Digital Twin")
st.caption("Real-Time Asset Condition Monitoring | Anomaly Detection | 3D CAD Twin Telemetry")
st.divider()

# Sidebar Controls
st.sidebar.header("🕹️ Control Panel & Telemetry Controls")
selected_state = st.sidebar.multiselect(
    "Filter Operational States:",
    options=df['Operational_State'].unique(),
    default=df['Operational_State'].unique()
)

filtered_df = df[df['Operational_State'].isin(selected_state)].reset_index(drop=True)

st.sidebar.subheader("⏱️ Live Timeline Playback")
sample_index = st.sidebar.slider(
    "Select Timestamp / Data Point:",
    min_value=0,
    max_value=len(filtered_df)-1,
    value=len(filtered_df)-1
)
current_row = filtered_df.iloc[sample_index]

# 1. TOP KPI METRICS ROW
kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)

kpi1.metric("Discharge Pressure", f"{current_row['A_Pres.PV']:.2f} bar")
kpi2.metric("Pump Vibration", f"{current_row['A_ACR_Pmp.SV']:.2f} m/s²")
kpi3.metric("Motor Temperature", f"{current_row['A_Temp.PV']:.1f} °C")

hi_value = current_row['Health_Index']
hi_status = current_row['Health_Status']

if hi_status == 'HEALTHY':
    kpi4.metric("Health Index (PHI)", f"{hi_value:.1f}%", delta="HEALTHY", delta_color="normal")
elif hi_status == 'WARNING':
    kpi4.metric("Health Index (PHI)", f"{hi_value:.1f}%", delta="WARNING", delta_color="off")
else:
    kpi4.metric("Health Index (PHI)", f"{hi_value:.1f}%", delta="CRITICAL", delta_color="inverse")

kpi5.metric("ML Anomaly Engine", "🚨 ANOMALY" if current_row['Is_Anomaly'] == 1 else "✅ NORMAL")

st.write("")

# 2. MAIN DASHBOARD CONTENT
col_charts, col_cad_maint = st.columns([2.2, 1])

with col_charts:
    st.subheader("📈 Real-Time Pressure Telemetry & Machine Learning Anomalies")
    
    fig_pres = go.Figure()
    fig_pres.add_trace(go.Scatter(
        x=filtered_df['Timestamp'], 
        y=filtered_df['A_Pres.PV'],
        mode='lines', 
        name='Discharge Pressure (bar)', 
        line=dict(color='#00B4D8', width=1.5)
    ))
    
    anomalies = filtered_df[filtered_df['Is_Anomaly'] == 1]
    fig_pres.add_trace(go.Scatter(
        x=anomalies['Timestamp'], 
        y=anomalies['A_Pres.PV'],
        mode='markers', 
        name='ML Anomaly Event', 
        marker=dict(color='#EF233C', size=7, symbol='x')
    ))
    
    fig_pres.add_vline(x=current_row['Timestamp'], line_width=1.5, line_dash="dash", line_color="#FFD166")
    
    fig_pres.update_layout(
        template="plotly_dark",
        height=400,
        margin=dict(l=10, r=10, t=30, b=10),
        xaxis_title="Timeline",
        yaxis_title="Pressure (bar)",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    st.plotly_chart(fig_pres, use_container_width=True)

with col_cad_maint:
    st.subheader("🖼️ 3D SolidWorks Digital Twin State")
    
    if current_row['Is_Anomaly'] == 1 or hi_status == 'CRITICAL':
        img_upper = os.path.join(BASE_DIR, 'pump_critical.PNG')
        img_lower = os.path.join(BASE_DIR, 'pump_critical.png')
        img_path = img_upper if os.path.exists(img_upper) else img_lower
        if os.path.exists(img_path):
            st.image(img_path, caption="🚨 3D Twin: Critical Thermal / Vibration Stress", use_container_width=True)
        else:
            st.error("🚨 CRITICAL STATE DETECTED")
    else:
        img_upper = os.path.join(BASE_DIR, 'pump_healthy.PNG')
        img_lower = os.path.join(BASE_DIR, 'pump_healthy.png')
        img_path = img_upper if os.path.exists(img_upper) else img_lower
        if os.path.exists(img_path):
            st.image(img_path, caption="✅ 3D Twin: Normal Operational Baseline", use_container_width=True)
        else:
            st.success("✅ SYSTEM HEALTHY")

    st.subheader("🛠️ Maintenance Decision Support")
    if current_row['Is_Anomaly'] == 1 or hi_status == 'CRITICAL':
        st.markdown("""
            <div class="status-card-critical">
                <h4>🚨 CRITICAL ALERT DETECTED</h4>
                <b>Action Plan:</b><br>
                • Inspect discharge valve & mechanical seals.<br>
                • Check shaft alignment & bearing vibration.<br>
                • Verify motor cooling fins.
            </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
            <div class="status-card-healthy">
                <h4>✅ SYSTEM HEALTHY</h4>
                <b>Status:</b> All mechanical parameters operating safely within baseline limits.
            </div>
        """, unsafe_allow_html=True)

st.divider()

# 3. BOTTOM TELEMETRY CHART
st.subheader("📊 Multi-Sensor Telemetry & Health Trend Over Time")

fig_hi = go.Figure()

fig_hi.add_trace(go.Scatter(
    x=filtered_df['Timestamp'],
    y=filtered_df['Health_Index'],
    mode='lines',
    name='Health Index (%)',
    line=dict(color='#2A9D8F', width=2)
))

fig_hi.add_trace(go.Scatter(
    x=filtered_df['Timestamp'],
    y=filtered_df['A_ACR_Pmp.SV'] * 10,
    mode='lines',
    name='Vibration Peak (x10)',
    line=dict(color='#E76F51', width=1, dash='dot')
))

fig_hi.add_vline(x=current_row['Timestamp'], line_width=2, line_dash="dash", line_color="#FFD166")

fig_hi.update_layout(
    template="plotly_dark",
    height=320,
    yaxis_title="Sensor Values & Health (%)",
    margin=dict(l=10, r=10, t=20, b=10),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
)

st.plotly_chart(fig_hi, use_container_width=True)
