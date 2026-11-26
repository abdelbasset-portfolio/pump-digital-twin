import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Set style
sns.set_theme(style="whitegrid")

# Load cleaned dataset
df = pd.read_csv('pump_A_cleaned.csv')
df['Timestamp'] = pd.to_datetime(df['Timestamp'], utc=True).dt.tz_localize(None)
df = df.dropna(subset=['Timestamp']).reset_index(drop=True)

print("=== ⚙️ Phase 2: Operational State Segmentation & Maintenance KPIs ===")


# Define operational state logic based on Pressure and Vibration thresholds
def classify_state(row):
    pressure = row['A_Pres.PV']
    pump_vib = row['A_ACR_Pmp.SV']

    if pressure < 2.0 and pump_vib < 5.0:
        return 'OFF / IDLE'
    elif pressure >= 2.0 and pump_vib < 50.0:
        return 'NORMAL OPERATION'
    else:
        return 'HIGH STRESS / TRANSIENT'


# Apply classification
df['Operational_State'] = df.apply(classify_state, axis=1)

# Calculate KPIs
total_records = len(df)
sample_interval_sec = 5  # 5-second interval between logs
total_hours = (total_records * sample_interval_sec) / 3600.0

state_counts = df['Operational_State'].value_counts()
state_percents = (state_counts / total_records) * 100
state_hours = (state_counts * sample_interval_sec) / 3600.0

# Build KPI Summary DataFrame
kpi_df = pd.DataFrame({
    'Record Count': state_counts,
    'Percentage (%)': state_percents.round(2),
    'Duration (Hours)': state_hours.round(2)
})

print(f"\n📊 Total Tracked Duration: {total_hours:.2f} Hours ({total_records:,} data points)")
print("\n=== 🏷️ Operating States Summary ===")
print(kpi_df)

# Save segmented data
df.to_csv('pump_A_segmented.csv', index=False)
print("\n✅ Segmented data saved to: pump_A_segmented.csv")

# Plot Operating States Distribution
plt.figure(figsize=(10, 5))
palette = {'OFF / IDLE': 'gray', 'NORMAL OPERATION': 'mediumseagreen', 'HIGH STRESS / TRANSIENT': 'crimson'}

ax = sns.countplot(data=df, x='Operational_State', palette=palette,
                   order=['OFF / IDLE', 'NORMAL OPERATION', 'HIGH STRESS / TRANSIENT'])
plt.title('Centrifugal Pump A - Operational States Distribution')
plt.ylabel('Log Count')
plt.xlabel('State')

# Annotate percentages on bars
for p in ax.patches:
    height = p.get_height()
    if height > 0:
        percentage = f'{100 * height / total_records:.1f}%'
        ax.annotate(percentage, (p.get_x() + p.get_width() / 2., height + 200),
                    ha='center', va='bottom', fontsize=10, fontweight='bold')

plt.tight_layout()
plt.savefig('pump_A_operating_states.png', dpi=300)
print("✅ Operating states chart saved to: pump_A_operating_states.png")
plt.show()