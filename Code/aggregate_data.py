import pandas as pd
import os
from datetime import datetime

# Mapping of file name prefixes to ICAO codes
AIRPORT_MAPPING = {
    'Daniel': 'PHNL',   # Honolulu
    'Hilo': 'PHTO',     # Hilo
    'Ellison': 'PHKO',  # Kona
    'Kahului': 'PHOG',  # Kahului
    'Lihue': 'PHLI'     # Lihue
}

def aggregate_hawaii_data(root_dir):
    all_flights = []
    
    # Iterate through folder (date-time snapshots)
    for foldername in sorted(os.listdir(root_dir)):
        folder_path = os.path.join(root_dir, foldername)
        if not os.path.isdir(folder_path):
            continue
            
        # Parse folder name (format: 2024-0702-1400)
        # Extract date and collection time
        try:
            parts = foldername.split('-')
            date_part = parts[0] + "-" + parts[1][:2] + "-" + parts[1][2:] # 2024-07-02
            snapshot_time = parts[2] # 1400
        except (IndexError, ValueError):
            continue
            
        for filename in os.listdir(folder_path):
            if filename.endswith('.csv') and not filename.startswith('all_'):
                file_path = os.path.join(folder_path, filename)
                
                prefix = filename.split('_')[0]
                origin_icao = AIRPORT_MAPPING.get(prefix, 'Unknown')
                
                if origin_icao == 'Unknown':
                    continue 
                
                try:
                    df = pd.read_csv(file_path)
                    
                    # Clean column names (strip whitespace)
                    df.columns = df.columns.str.strip()
                    
                    # Required columns check
                    if not {'Flight', 'To', 'Sched.'}.issubset(df.columns):
                        continue

                    # Add metadata
                    df['Origin_ICAO'] = origin_icao
                    df['Flight_Date'] = date_part
                    df['Snapshot_Time'] = snapshot_time
                    df['Folder_Source'] = foldername
                    
                    all_flights.append(df)
                except Exception as e:
                    print(f"Error reading {file_path}: {e}")
                    
    if not all_flights:
        return None
        
    combined_df = pd.concat(all_flights, ignore_index=True)
    
    # --- Deduplication Logic ---
    # Since we have multiple snapshots (e.g. 1400, 1730), a flight might appear twice.
    # We want to keep the unique flight for that date.
    # We sort by Snapshot_Time descending to keep the most recent "Updated" info if it exists.
    combined_df = combined_df.sort_values(by=['Flight_Date', 'Snapshot_Time'], ascending=[True, False])
    
    # Drop duplicates based on Flight Number, Date, Origin, and Destination
    # This keeps only one entry per flight per day (the one from the latest snapshot)
    initial_count = len(combined_df)
    combined_df = combined_df.drop_duplicates(subset=['Flight', 'Flight_Date', 'Origin_ICAO', 'To', 'Sched.'], keep='first')
    
    print(f"Removed {initial_count - len(combined_df)} duplicate records across snapshots.")
    return combined_df

if __name__ == "__main__":
    data_root = r'C:\Users\pengy\OneDrive\Desktop\Hawaii\Data'
    output_path = r'C:\Users\pengy\OneDrive\Desktop\Hawaii\Data\aggregated_hawaii_flights.csv'
    
    df = aggregate_hawaii_data(data_root)
    if df is not None:
        # Initial cleaning
        # Remove empty rows or headers if they exist in CSVs
        df = df.dropna(subset=['Flight', 'To', 'Sched.'])
        
        # Save to CSV
        df.to_csv(output_path, index=False)
        print(f"\nSaved {len(df)} rows to {output_path}")
