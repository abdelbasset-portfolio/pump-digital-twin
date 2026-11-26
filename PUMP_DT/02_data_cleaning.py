import os
import pandas as pd
import numpy as np

data_dir = 'data'
files_config = [
    {'name': 'A_2024-04-10.csv', 'sep': ','},
    {'name': 'A_2024-06-11.csv', 'sep': ','},
    {'name': 'A_2024-10-30.csv', 'sep': ';'}
]

processed_dfs = []

print("=== 🧹 Step 1: Loading & Standardizing Datasets ===")

for config in files_config:
    file_name = config['name']
    delimiter = config['sep']
    file_path = os.path.join(data_dir, file_name) if os.path.exists(data_dir) else file_name

    if os.path.exists(file_path):
        df = pd.read_csv(file_path, sep=delimiter)

        # Clean column names (strip spaces)
        df.columns = df.columns.str.strip()

        # Convert Timestamp
        df['Timestamp'] = pd.to_datetime(df['Timestamp'])

        # Convert all sensor columns to numeric floats forcibly
        sensor_cols = [c for c in df.columns if c != 'Timestamp']
        for col in sensor_cols:
            if df[col].dtype == 'object':
                # Convert European style decimal commas (e.g., '1,23' -> '1.23') if any exist
                df[col] = df[col].astype(str).str.replace(',', '.')
            df[col] = pd.to_numeric(df[col], errors='coerce')

        print(f"\n✅ Successfully read & converted: {file_name}")
        print(f"  • Shape: {df.shape}")
        print(f"  • Time range: {df['Timestamp'].min()} ---> {df['Timestamp'].max()}")
        print(f"  • Missing/Invalid values: {df[sensor_cols].isnull().sum().sum()}")

        processed_dfs.append(df)
    else:
        print(f"❌ File not found: {file_path}")

# Combine all dataframes
full_df = pd.concat(processed_dfs, ignore_index=True)
full_df = full_df.sort_values(by='Timestamp').reset_index(drop=True)

print(f"\n=== 🔗 Merged Dataset Overview ===")
print(f"• Total Combined Records: {len(full_df):,}")

# Step 2: Interpolation for Sensor Gaps
print("\n=== 🛠️ Step 2: Cleaning Missing Values via Interpolation ===")
sensor_cols = [c for c in full_df.columns if c != 'Timestamp']

full_df[sensor_cols] = full_df[sensor_cols].interpolate(method='linear').bfill().ffill()

print(f"• Total missing values remaining after interpolation: {full_df[sensor_cols].isnull().sum().sum()}")

# Step 3: Save Cleaned Dataset
output_file = 'pump_A_cleaned.csv'
full_df.to_csv(output_file, index=False)
print(f"\n🎉 Cleaned dataset saved to: {output_file}")

# Step 4: Summary Statistics
print("\n=== 📊 Engineering Descriptive Statistics ===")
stats = full_df[sensor_cols].describe().T[['mean', 'std', 'min', '50%', 'max']]
stats.columns = ['Mean', 'Std Dev', 'Min', 'Median (50%)', 'Max']
print(stats)