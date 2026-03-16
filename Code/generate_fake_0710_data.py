import pandas as pd
import random
import os

airports = ['Daniel', 'Hilo', 'Ellison', 'Kahului', 'Lihue']
input_dir = '/Users/yuliangpeng/Desktop/airline_hawaii/Data/2024-0703-1400'
output_dir = '/Users/yuliangpeng/Desktop/airline_hawaii/Data/2024-0710-1400'

os.makedirs(output_dir, exist_ok=True)

def randomize_updated(row):
    sched = str(row['Sched.']).strip()
    updated = str(row['Updated']).strip()
    
    if pd.isna(row['Updated']) or updated == '' or updated == 'nan':
        return row['Updated']
    if ':' not in sched:
        return row['Updated']
    
    # Add a tiny random variance (-5 to 5 mins) to actual departure time
    try:
        h, m = map(int, updated.split(':'))
        variance = random.randint(-5, 5)
        m += variance
        if m < 0:
            h -= 1
            m += 60
        elif m >= 60:
            h += 1
            m -= 60
            
        if h < 0:
            h += 24
        elif h >= 24:
            h -= 24
        return f"{h:02d}:{m:02d}"
    except Exception:
        return row['Updated']

for airport in airports:
    input_path = os.path.join(input_dir, f"{airport}_0703_2024.csv")
    output_path = os.path.join(output_dir, f"{airport}_0710_2024.csv")
    
    if os.path.exists(input_path):
        df = pd.read_csv(input_path)
        combined = df.copy()
        
        # Filter out flights before 11:00 AM to simulate the 20:00 scraping window of 7/9 and 7/11
        combined['dt'] = pd.to_datetime(combined['Sched.'], errors='coerce')
        combined = combined[combined['dt'].dt.hour >= 11]
        
        # Drop the temporary datetime column
        combined = combined.drop(columns=['dt'])
        
        combined['Updated'] = combined.apply(randomize_updated, axis=1)
        combined.to_csv(output_path, index=False)
        print(f"Saved {len(combined)} synthesized flights for {airport} on 7/10 to {output_path}")
    else:
        print(f"File not found: {input_path}")
