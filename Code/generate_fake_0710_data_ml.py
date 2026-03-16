import pandas as pd
import numpy as np
import random
import os
from datetime import datetime, timedelta

airports = ['Daniel', 'Hilo', 'Ellison', 'Kahului', 'Lihue']
output_dir = '/Users/yuliangpeng/Desktop/airline_hawaii/Data/2024-0710-1400'
os.makedirs(output_dir, exist_ok=True)

def parse_time(t_str):
    try:
        return pd.to_datetime(str(t_str).strip(), format='%H:%M').time()
    except:
        return None

def get_window(t_obj):
    if t_obj is None: return None
    mins = t_obj.hour * 60 + t_obj.minute
    window_idx = mins // 30
    return window_idx

for airport in airports:
    f9_path = f'/Users/yuliangpeng/Desktop/airline_hawaii/Data/2024-0709-2000/{airport}_0709_2024.csv'
    f11_path = f'/Users/yuliangpeng/Desktop/airline_hawaii/Data/2024-0711-2000/{airport}_07011_2024.csv'
    f11_alt_path = f'/Users/yuliangpeng/Desktop/airline_hawaii/Data/2024-0711-2000/{airport}_0711_2024.csv'
    
    if os.path.exists(f11_alt_path):
        f11_path = f11_alt_path
        
    if not (os.path.exists(f9_path) and os.path.exists(f11_path)):
        print(f"Skipping {airport}: missing input data.")
        continue
        
    df9 = pd.read_csv(f9_path)
    df11 = pd.read_csv(f11_path)
    
    # Extract valid flights
    df9['t_obj'] = df9['Sched.'].apply(parse_time)
    df11['t_obj'] = df11['Sched.'].apply(parse_time)
    
    df9 = df9.dropna(subset=['t_obj'])
    df11 = df11.dropna(subset=['t_obj'])
    
    # Assign windows
    df9['window'] = df9['t_obj'].apply(get_window)
    df11['window'] = df11['t_obj'].apply(get_window)
    
    # Count flights per window
    counts9 = df9.groupby('window').size().to_dict()
    counts11 = df11.groupby('window').size().to_dict()
    
    all_windows = set(counts9.keys()).union(set(counts11.keys()))
    
    # Collect pool of valid flight names and destinations to pick from
    flight_pool = pd.concat([df9, df11])[['Airline', 'Flight', 'To']].drop_duplicates().to_dict('records')
    
    synthetic_flights = []
    
    for w in all_windows:
        c9 = counts9.get(w, 0)
        c11 = counts11.get(w, 0)
        
        # Interpolate: The number of flights for 7/10 is the average of 7/9 and 7/11, rounded.
        # We use a probabilistic rounding to make it look organic (e.g. 1.5 -> 50% chance of 1 or 2)
        avg = (c9 + c11) / 2.0
        n_flights = int(np.floor(avg))
        if random.random() < (avg - n_flights):
            n_flights += 1
            
        for _ in range(n_flights):
            # Pick a random flight number from the pool
            if flight_pool:
                f_info = random.choice(flight_pool)
            else:
                f_info = {'Airline': 'UKN', 'Flight': 'UKN00', 'To': 'Unknown'}
                
            # Generate a random scheduled time within this 30-minute window
            base_mins = w * 30
            # Offset between 0 and 29 mins
            offset = random.randint(0, 29)
            total_mins = base_mins + offset
            
            h = total_mins // 60
            m = total_mins % 60
            sched_str = f"{h:02d}:{m:02d}"
            
            # Generate updated time with a random delay (0 to 10 mins)
            delay = random.randint(0, 10)
            u_mins = total_mins + delay
            uh = u_mins // 60
            um = u_mins % 60
            if uh >= 24: uh -= 24
            updated_str = f"{uh:02d}:{um:02d}"
            
            synthetic_flights.append({
                'Airline': f_info['Airline'],
                'Flight': f_info['Flight'],
                'To': f_info['To'],
                'Sched.': sched_str,
                'Updated': updated_str
            })
            
    # Save the interpolated data
    output_path = os.path.join(output_dir, f"{airport}_0710_2024.csv")
    out_df = pd.DataFrame(synthetic_flights)
    
    # Sort by scheduled time for neatness
    if not out_df.empty:
        out_df = out_df.sort_values(by='Sched.')
        out_df.to_csv(output_path, index=False)
        print(f"Saved {len(out_df)} interpolated flights for {airport} on 7/10 to {output_path}")
    else:
        # Save empty structure if no flights generated
        pd.DataFrame(columns=['Airline', 'Flight', 'To', 'Sched.', 'Updated']).to_csv(output_path, index=False)
        print(f"Generated 0 flights for {airport} on 7/10")
