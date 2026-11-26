import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

# Set visual style
sns.set_theme(style="darkgrid")

# Load dataset with Health Index
df = pd.read_csv('pump_A_health_index.csv')
df['Timestamp'] = pd.to_datetime(df['Timestamp'], utc=True).dt.tz_localize(None)

print("=== 🤖 Phase 5: Machine Learning Anomaly Detection (Isolation Forest) ===")

# Select numerical features for training
feature_cols = [
    'A_ACR_Mot.PV', 'A_ACR_Mot.SV', 'A_ACR_Mot.TV',
    'A_ACR_Pmp.PV', 'A_ACR_Pmp.SV', 'A_ACR_Pmp.TV',
    'A_Pres.PV', 'A_Temp.PV'
]

X = df[feature_cols].copy()

# Step 1: Feature Scaling
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Step 2: Fit Isolation Forest Model
# Set expected contamination rate ~5%
iso_forest = IsolationForest(n_estimators=100, contamination=0.05, random_state=42, n_jobs=-1)
df['Anomaly_Prediction'] = iso_forest.fit_predict(X_scaled)

# Convert prediction: 1 = Normal, -1 = Anomaly
df['Is_Anomaly'] = df['Anomaly_Prediction'].apply(lambda x: 1 if x == -1 else 0)

# Save output
df.to_csv('pump_A_ml_anomalies.csv', index=False)
print("✅ Machine learning predictions computed & saved to: pump_A_ml_anomalies.csv")

# Summary Results
total_anomalies = df['Is_Anomaly'].sum()
anomaly_pct = (total_anomalies / len(df)) * 100

print(f"\n📊 Isolation Forest Model Summary:")
print(f"  • Total Data Points Evaluated: {len(df):,}")
print(f"  • Detected Anomalies:         {total_anomalies:,} ({anomaly_pct:.2f}%)")
print(f"  • Normal Operating Points:    {len(df) - total_anomalies:,} ({100 - anomaly_pct:.2f}%)")

# Cross Validation with Engineering Health Status
print("\n=== 🔄 Cross Validation: ML Anomalies vs. Health Status ===")
cross_tab = pd.crosstab(df['Health_Status'], df['Is_Anomaly'], margins=True)
cross_tab.columns = ['Normal (0)', 'Anomaly (1)', 'Total']
print(cross_tab)

# Plotting Anomalies on Pressure & Vibration Signals
plt.figure(figsize=(14, 6))

# Plot Pressure line
plt.plot(df['Timestamp'], df['A_Pres.PV'], color='royalblue', alpha=0.6, linewidth=0.8, label='Discharge Pressure (bar)')

# Scatter Anomalies
anomalies_df = df[df['Is_Anomaly'] == 1]
plt.scatter(anomalies_df['Timestamp'], anomalies_df['A_Pres.PV'], color='red', s=12, label='ML Detected Anomaly', zorder=5)

plt.title('Centrifugal Pump A - Machine Learning Anomaly Detection Overlay')
plt.ylabel('Pressure (bar)')
plt.xlabel('Timestamp')
plt.legend(loc='upper right')
plt.tight_layout()
plt.savefig('pump_A_ml_anomalies.png', dpi=300)
print("\n✅ Saved anomaly plot: pump_A_ml_anomalies.png")
plt.show()