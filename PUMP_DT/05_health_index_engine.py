import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="darkgrid")

# Load health index dataset
df = pd.read_csv('pump_A_health_index.csv')
df['Timestamp'] = pd.to_datetime(df['Timestamp'], utc=True).dt.tz_localize(None)

print("=== 📈 Rendering Pump Health Index Visualizations ===")

# Plot 1: Health Index Timeline
plt.figure(figsize=(14, 5))
plt.plot(df['Timestamp'], df['Health_Index'], color='forestgreen', linewidth=0.9, label='Pump Health Index (%)')
plt.axhline(85, color='orange', linestyle='--', linewidth=1.5, label='Warning Threshold (85%)')
plt.axhline(60, color='red', linestyle='--', linewidth=1.5, label='Critical Threshold (60%)')
plt.title('Centrifugal Pump A - Continuous Health Index & Condition Monitoring')
plt.ylabel('Health Index (%)')
plt.xlabel('Timestamp')
plt.ylim(-5, 105)
plt.legend(loc='lower left')
plt.tight_layout()
plt.savefig('pump_A_health_timeline.png', dpi=300)
print("✅ Saved timeline chart: pump_A_health_timeline.png")
plt.show()

# Plot 2: Health Status Categorical Distribution
plt.figure(figsize=(8, 5))
palette_dict = {'HEALTHY': 'forestgreen', 'WARNING': 'orange', 'CRITICAL': 'crimson'}
ax = sns.countplot(data=df, x='Health_Status', hue='Health_Status', palette=palette_dict, order=['HEALTHY', 'WARNING', 'CRITICAL'], legend=False)

plt.title('Centrifugal Pump A - Health Status Distribution')
plt.ylabel('Data Point Count')
plt.xlabel('Health Status')

# Annotate values on top of bars
total_len = len(df)
for p in ax.patches:
    height = p.get_height()
    if height > 0:
        pct = f'{100 * height / total_len:.2f}%'
        ax.annotate(f'{height:,}\n({pct})', (p.get_x() + p.get_width() / 2., height + 500),
                    ha='center', va='bottom', fontsize=9, fontweight='bold')

plt.tight_layout()
plt.savefig('pump_A_health_distribution.png', dpi=300)
print("✅ Saved distribution chart: pump_A_health_distribution.png")
plt.show()