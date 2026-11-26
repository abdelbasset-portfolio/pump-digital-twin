import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Set visual style
sns.set_theme(style="darkgrid")
plt.rcParams.update({'font.size': 10})

# Load cleaned dataset
df = pd.read_csv('pump_A_cleaned.csv')

# Convert Timestamp and drop timezone / NaTs
df['Timestamp'] = pd.to_datetime(df['Timestamp'], utc=True).dt.tz_localize(None)
df = df.dropna(subset=['Timestamp']).reset_index(drop=True)

print(f"=== 📉 Generating Exploratory Data Analysis Plots ({len(df):,} records) ===")

# Create multi-panel time series plot
fig, axes = plt.subplots(3, 1, figsize=(14, 10), sharex=True)

# 1. Discharge Pressure Plot
axes[0].plot(df['Timestamp'], df['A_Pres.PV'], color='crimson', linewidth=0.8, label='Discharge Pressure (bar)')
axes[0].set_ylabel('Pressure [bar]')
axes[0].set_title('Centrifugal Pump A - Operational & Health Signals Over Time')
axes[0].legend(loc='upper right')

# 2. Vibration / Acceleration Plot
axes[1].plot(df['Timestamp'], df['A_ACR_Pmp.SV'], color='darkorange', linewidth=0.8, alpha=0.8, label='Pump Accel Peak (m/s²)')
axes[1].plot(df['Timestamp'], df['A_ACR_Mot.SV'], color='royalblue', linewidth=0.8, alpha=0.7, label='Motor Accel Peak (m/s²)')
axes[1].set_ylabel('Vibration [m/s²]')
axes[1].legend(loc='upper right')

# 3. Temperature Profile Plot
axes[2].plot(df['Timestamp'], df['A_ACR_Pmp.TV'], color='darkred', linewidth=1, label='Pump Sensor Temp (°C)')
axes[2].plot(df['Timestamp'], df['A_ACR_Mot.TV'], color='navy', linewidth=1, label='Motor Sensor Temp (°C)')
axes[2].plot(df['Timestamp'], df['A_Temp.PV'], color='teal', linewidth=1, label='Motor Casing Temp (°C)')
axes[2].set_ylabel('Temperature [°C]')
axes[2].set_xlabel('Timestamp')
axes[2].legend(loc='upper right')

plt.tight_layout()

# Save plot to project folder
plot_filename = 'pump_A_eda_signals.png'
plt.savefig(plot_filename, dpi=300)
print(f"✅ Time-series analysis plot saved to: {plot_filename}")

# Display plot window
plt.show()

# Correlation Matrix Heatmap
plt.figure(figsize=(10, 8))
numeric_cols = [c for c in df.columns if c != 'Timestamp']
corr = df[numeric_cols].corr()

sns.heatmap(corr, annot=True, fmt=".2f", cmap='coolwarm', vmin=-1, vmax=1, square=True)
plt.title('Sensor Correlation Matrix - Centrifugal Pump A')
plt.tight_layout()

corr_filename = 'pump_A_correlation.png'
plt.savefig(corr_filename, dpi=300)
print(f"✅ Correlation matrix heatmap saved to: {corr_filename}")

plt.show()