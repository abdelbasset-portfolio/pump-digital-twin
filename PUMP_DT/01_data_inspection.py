import os
import pandas as pd

# File paths
data_dir = 'data'
files = [
    'A_2024-04-10.csv',
    'A_2024-06-11.csv',
    'A_2024-10-30.csv'
]

print("=== 🔍 Centrifugal Pump A - Robust Data Inspection ===")

dataframes = {}

for file in files:
    file_path = os.path.join(data_dir, file) if os.path.exists(data_dir) else file

    if os.path.exists(file_path):
        df = pd.read_csv(file_path)

        # Clean column names (strip spaces)
        df.columns = df.columns.str.strip()

        # Find time column flexibly
        time_col = [col for col in df.columns if 'time' in col.lower()]

        if time_col:
            t_col_name = time_col[0]
            df[t_col_name] = pd.to_datetime(df[t_col_name])
            dataframes[file] = df

            print(f"\n📂 File: {file}")
            print(f"  • Total Records:  {len(df):,}")
            print(f"  • Start Time:     {df[t_col_name].min()}")
            print(f"  • End Time:       {df[t_col_name].max()}")
            print(f"  • Duration:       {df[t_col_name].max() - df[t_col_name].min()}")
            print(f"  • Missing Values: {df.isnull().sum().sum()}")
            print(f"  • Columns List:   {list(df.columns)}")
        else:
            print(f"\n❌ Could not find timestamp column in {file}")
    else:
        print(f"\n❌ File not found: {file_path}")

# Print sample of the first file
if files[0] in dataframes:
    print(f"\n=== 📊 Data Sample ({files[0]}) ===")
    print(dataframes[files[0]].head(3))