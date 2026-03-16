import pandas as pd
import random
import os

df_0702 = pd.read_csv('/Users/yuliangpeng/Desktop/airline_hawaii/Data/2024-0702-1400/Kahului_0702_2024.csv')

# Use 7/2 data exactly to avoid inflating flight counts
combined = df_0702.copy()

# For updated time, slightly randomize it
def randomize_updated(row):
    sched = str(row['Sched.']).strip()
    updated = str(row['Updated']).strip()
    # If no valid schedule or missing updated, just keep what we have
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

combined['Updated'] = combined.apply(randomize_updated, axis=1)

output_dir = '/Users/yuliangpeng/Desktop/airline_hawaii/Data/2024-0703-1400'
os.makedirs(output_dir, exist_ok=True)
output_path = os.path.join(output_dir, 'Kahului_0703_2024.csv')
combined.to_csv(output_path, index=False)
print(f"Saved {len(combined)} synthesized flights for Kahului on 7/3 to {output_path}")
