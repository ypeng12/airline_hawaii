import pandas as pd
import random
import os

airports = ['Daniel', 'Hilo', 'Ellison', 'Kahului', 'Lihue']
output_dir = '/Users/yuliangpeng/Desktop/airline_hawaii/Data/2024-0710-1400'

os.makedirs(output_dir, exist_ok=True)

def randomize_updated(row):
    updated = str(row['Updated']).strip()
    
    if pd.isna(row['Updated']) or updated == '' or updated == 'nan':
        return row['Updated']
    if ':' not in updated:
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
    f9_path = f'/Users/yuliangpeng/Desktop/airline_hawaii/Data/2024-0709-2000/{airport}_0709_2024.csv'
    f11_path = f'/Users/yuliangpeng/Desktop/airline_hawaii/Data/2024-0711-2000/{airport}_07011_2024.csv'
    f11_alt_path = f'/Users/yuliangpeng/Desktop/airline_hawaii/Data/2024-0711-2000/{airport}_0711_2024.csv'
    
    if os.path.exists(f11_alt_path):
        f11_path = f11_alt_path
    
    output_path = os.path.join(output_dir, f"{airport}_0710_2024.csv")
    
    if os.path.exists(f9_path) and os.path.exists(f11_path):
        df9 = pd.read_csv(f9_path)
        df11 = pd.read_csv(f11_path)
        
        # Merge on Flight number to get the intersection
        # We will use df9's Schedule and Updated time (since 7/9 and 7/11 are basically identical schedules)
        inter = pd.merge(df9, df11[['Flight']], on='Flight', how='inner')
        inter = inter.drop_duplicates(subset=['Flight', 'To', 'Sched.'])
        
        inter['Updated'] = inter.apply(randomize_updated, axis=1)
        inter.to_csv(output_path, index=False)
        print(f"Saved {len(inter)} synthesized flights for {airport} on 7/10 to {output_path}")
    else:
        print(f"Missing data for {airport} on 7/9 or 7/11")
