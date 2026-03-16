import pandas as pd
import matplotlib.pyplot as plt
import os
from datetime import datetime, timedelta

def generate_weekly_charts(csv_path, interval_minutes):
    df = pd.read_csv(csv_path)
    
    # Map ICAO to Names for Legend
    ICAO_NAMES = {
        'PHNL': 'Daniel',
        'PHTO': 'Hilo',
        'PHKO': 'Ellison',
        'PHOG': 'Kahului',
        'PHLI': 'Lihue'
    }
    df['Airport'] = df['Origin_ICAO'].map(ICAO_NAMES)
    
    # Convert Flight_Date and Sched. to datetime objects
    df['Date_Obj'] = pd.to_datetime(df['Flight_Date'])
    df['Weekday'] = df['Date_Obj'].dt.strftime('%A') # e.g., "Monday"
    
    # Clean Sched. column and convert to datetime objects
    df['dt'] = pd.to_datetime(df['Sched.'], errors='coerce')
    df = df.dropna(subset=['dt'])
    
    # Round down to the interval
    df['Time_Bin'] = df['dt'].dt.floor(f'{interval_minutes}min').dt.strftime('%H:%M')
    
    # Group by Week (Monday-Sunday)
    # Using year-week number for consistent grouping
    df['Year'] = df['Date_Obj'].dt.year
    df['Week_Num'] = df['Date_Obj'].dt.isocalendar().week
    
    # Create the complete time range for the x-axis
    start_time = datetime.strptime("00:00", "%H:%M")
    time_bins = []
    current_time = start_time
    while current_time < start_time + timedelta(days=1):
        time_bins.append(current_time.strftime("%H:%M"))
        current_time += timedelta(minutes=interval_minutes)
        
    # Group and count
    grouped = df.groupby(['Year', 'Week_Num', 'Flight_Date', 'Weekday', 'Time_Bin', 'Airport']).size().reset_index(name='count')
    
    # Custom color palette
    colors = {
        'Daniel': 'blue',
        'Ellison': 'red',
        'Hilo': 'green',
        'Kahului': 'cyan',
        'Lihue': 'magenta'
    }

    # Iterate through each week and assign a simple counter (Week 1, Week 2, etc.)
    weeks = sorted(grouped[['Year', 'Week_Num']].drop_duplicates().values.tolist())
    
    for idx, (year, week) in enumerate(weeks, start=1):
        week_label = f"Week {idx}"
        week_data = grouped[(grouped['Year'] == year) & (grouped['Week_Num'] == week)]
        dates_in_week = sorted(week_data['Flight_Date'].unique())
        
        # Plotting: up to 7 days per week
        fig, axes = plt.subplots(2, 4, figsize=(24, 12), sharey=True)
        fig.suptitle(f'Weekly Departure from Hawaii Five Airports - {interval_minutes} min interval ({week_label})', fontsize=20)
        axes = axes.flatten()
        
        for i, date in enumerate(dates_in_week):
            ax = axes[i]
            date_data = week_data[week_data['Flight_Date'] == date]
            weekday = date_data['Weekday'].iloc[0]
            
            # Pivot for stacked bar
            pivot_df = date_data.pivot(index='Time_Bin', columns='Airport', values='count').fillna(0)
            
            # Reindex to include all time bins
            pivot_df = pivot_df.reindex(time_bins).fillna(0)
            
            # Plot stacked bar
            pivot_df.plot(kind='bar', stacked=True, ax=ax, color=[colors.get(c, 'grey') for c in pivot_df.columns], width=0.8)
            
            ax.set_title(f"{date} ({weekday})", fontsize=14)
            ax.set_xlabel("Time", fontsize=10)
            ax.set_ylabel("Number of Flights", fontsize=10)
            
            # X-axis cleanup
            tick_spacing = 4 if interval_minutes == 30 else 2
            ax.set_xticks(range(0, len(time_bins), tick_spacing))
            ax.set_xticklabels(time_bins[::tick_spacing], rotation=45, ha='right', fontsize=8)
            
            ax.legend(title='Airport', fontsize=8)

        # Hide unused subplots
        for i in range(len(dates_in_week), len(axes)):
            axes[i].axis('off')

        plt.tight_layout(rect=[0, 0.03, 1, 0.95])
        output_filename = f"departure_series_{interval_minutes}min_{week_label.replace(' ', '')}.png"
        plt.savefig(output_filename, dpi=300)
        print(f"Saved: {output_filename}")
        plt.close()

if __name__ == "__main__":
    csv_path = 'aggregated_hawaii_flights.csv'
    if os.path.exists(csv_path):
        generate_weekly_charts(csv_path, 30)
        generate_weekly_charts(csv_path, 60)
    else:
        print(f"Error: {csv_path} not found.")
