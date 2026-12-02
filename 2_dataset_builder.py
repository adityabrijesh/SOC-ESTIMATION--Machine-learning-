import pandas as pd
import os

DATA_FOLDER = "data" 
METADATA_FILE = "metadata.csv"

def voltage_to_soc(v):
    """
    Standard Li-ion 3S pack: 12.6V (100%) to 9.0V (0%).
    """
    upper = 12.6
    lower = 9.0
    
    if v >= upper: return 100.0
    if v <= lower: return 0.0
    
    soc = ((v - lower) / (upper - lower)) * 100
    return round(soc, 2)

def build_master_dataset():
    if not os.path.exists(METADATA_FILE):
        print(f"Error: {METADATA_FILE} not found!")
        return
        
    metadata = pd.read_csv(METADATA_FILE)
    discharge_files = metadata[metadata['type'] == 'discharge']
    
    master_list = []
    print(f"Found {len(discharge_files)} cycles. Processing...")

    for index, row in discharge_files.iterrows():
        fname = str(row['filename']).strip()
        if not fname.lower().endswith('.csv'):
            fname += '.csv'
            
        file_path = os.path.join(DATA_FOLDER, fname)
        
        if os.path.exists(file_path):
            try:
                df = pd.read_csv(file_path)
                
                # 1. Calculate the 'Target' the ML will try to predict
                df['True_SOC'] = df['Voltage_measured'].apply(voltage_to_soc)
                
                # 2. Create the smoothed feature (matching the live dashboard)
                # window=5 means it looks at the last 5 seconds
                df['V_smooth'] = df['Voltage_measured'].rolling(window=5).mean()
                
                # 3. Keep only the columns the model uses
                cols = ['Voltage_measured', 'V_smooth', 'Current_measured', 'Temperature_measured', 'True_SOC']
                df = df[cols]
                
                master_list.append(df)
            except Exception as e:
                print(f"Skipping {fname}: Error reading file ({e})")
        else:
            print(f"Warning: File {fname} listed in metadata but not found in folder.")

    if master_list:
        master_df = pd.concat(master_list, ignore_index=True)
        
        # REMOVE NaN: Rolling average creates 4 empty rows at the start of every file
        master_df = master_df.dropna() 
        
        # OPTIONAL: Shuffle the data. This helps the Random Forest avoid 
        # "memorizing" the order of your files.
        master_df = master_df.sample(frac=1, random_state=42).reset_index(drop=True)
        
        master_df.to_csv("master_training_data.csv", index=False)
        print("-" * 30)
        print(f"SUCCESS: 'master_training_data.csv' created.")
        print(f"Total Data Points: {len(master_df)}")
        print(f"Features included: {list(master_df.columns[:-1])}")
    else:
        print(f"ERROR: No valid data found. Check your 'data' folder and 'metadata.csv'.")

if __name__ == "__main__":
    build_master_dataset()