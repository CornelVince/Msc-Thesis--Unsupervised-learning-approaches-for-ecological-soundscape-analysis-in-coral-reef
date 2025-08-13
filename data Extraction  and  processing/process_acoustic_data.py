import os
import pandas as pd
import numpy as np
import re

def read_and_merge_indices_files(parent_folder):
    df_list = []
    for root, dirs, files in os.walk(parent_folder):
        if "Towsey.Acoustic" in dirs:
            towsey_path = os.path.join(root, "Towsey.Acoustic")
            print(f"Processing: {towsey_path}")
            
            for file in os.listdir(towsey_path):
                if file.endswith(".Indices.csv"):
                    file_path = os.path.join(towsey_path, file)
                    print(f"Found .Indices file: {file_path}")
                    
                    match = re.search(r"(\d{4}-\d{2}-\d{2})[_-](\d{1,2})h?(\d{2})?[-_]?(\d{1,2})?h?", file)
                    if match:
                        file_date = match.group(1)
                        start_hour = match.group(2).zfill(2)
                        start_minute = match.group(3) if match.group(3) else "00"
                        start_time = f"{start_hour}:{start_minute}"
                    else:
                        file_date, start_time = None, None
                    
                    try:
                        df = pd.read_csv(file_path, delimiter="\t", engine="python")
                        df.insert(0, "date", file_date)
                        df.insert(1, "time", start_time)
                        
                        if 'ResultMinute' in df.columns:
                            df['time'] = pd.to_datetime(df['time'], format='%H:%M') + pd.to_timedelta(df['ResultMinute'], unit='m')
                            df['time'] = df['time'].dt.strftime('%H:%M')
                        
                        df_list.append(df)
                    except Exception as e:
                        print(f"Error reading {file_path}: {e}")
    
    if df_list:
        merged_df = pd.concat(df_list, ignore_index=True)
        output_file = os.path.join(parent_folder, "merged_output_final.Indices.csv")
        merged_df.to_csv(output_file, index=False, sep="\t")
        print(f"Successfully merged {len(df_list)} .Indices files into: {output_file}")
        print("Merged DataFrame columns:", merged_df.columns.tolist())
        return merged_df
    else:
        print("No .Indices files found in any Towsey.Acoustic folder.")
        return None

def process_time_data(df):
    if 'comp_time' in df.columns:
        df['hr-time'] = df['comp_time'].apply(lambda x: float(x.split(":")[0]) + float(x.split(":")[1]) / 60)
        df['rnddwn_time'] = np.floor(df['hr-time'])
        return df
    else:
        print("Error: 'comp_time' column is missing from the data.")
        return None

def main():
    parent_folder = r"D:\new\Ilha Mocambique 2022 and selection for Marius\2-L2\Logger_8-9Abril indicesOutput00"
    
    merged_df = read_and_merge_indices_files(parent_folder)
    if merged_df is not None:
        processed_df = process_time_data(merged_df)
        if processed_df is not None:
            output_file = os.path.join(parent_folder, "final_merged_output.csv")
            processed_df.to_csv(output_file, index=False)
            print(f"Final processed data saved to: {output_file}")

if __name__ == "__main__":
    main()
