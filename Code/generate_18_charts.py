import pandas as pd
import matplotlib.pyplot as plt
import os
from datetime import datetime, timedelta
from docx import Document
from docx.shared import Inches

def create_18days_chart(csv_path, interval_minutes, output_filename):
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
    df['Weekday'] = df['Date_Obj'].dt.strftime('%A')

    # Clean Sched. column and convert to datetime objects
    df['dt'] = pd.to_datetime(df['Sched.'], errors='coerce')
    df = df.dropna(subset=['dt'])

    # Round down to the interval
    df['Time_Bin'] = df['dt'].dt.floor(f'{interval_minutes}min').dt.strftime('%H:%M')

    # Create the complete time range for the x-axis
    start_time = datetime.strptime("00:00", "%H:%M")
    time_bins = []
    current_time = start_time
    while current_time < start_time + timedelta(days=1):
        time_bins.append(current_time.strftime("%H:%M"))
        current_time += timedelta(minutes=interval_minutes)

    # Group and count
    grouped = df.groupby(['Flight_Date', 'Weekday', 'Time_Bin', 'Airport']).size().reset_index(name='count')

    # Find the maximum count per time bin to set identical Y-axis limits
    max_count = 0
    all_dates = sorted(grouped['Flight_Date'].unique())
    
    # Select 18 days starting from 2024-07-02, excluding Mondays
    target_dates = []
    for d in all_dates:
        if d >= '2024-07-02':
            dt_obj = datetime.strptime(d, "%Y-%m-%d")
            if dt_obj.weekday() != 0:  # 0 is Monday
                target_dates.append(d)
                if len(target_dates) == 18:
                    break

    # Calculate Max Height for uniform Y-axis across all 18 subplots
    for date in target_dates:
        date_data = grouped[grouped['Flight_Date'] == date]
        if not date_data.empty:
            pivot_df = date_data.pivot(index='Time_Bin', columns='Airport', values='count').fillna(0)
            max_sum = pivot_df.sum(axis=1).max()
            if max_sum > max_count:
                max_count = max_sum

    # Set uniform y_max across the grid
    y_max = max_count + max(1, int(max_count * 0.1))

    # Custom color palette
    colors = {
        'Daniel': 'blue',
        'Ellison': 'red',
        'Hilo': 'green',
        'Kahului': 'cyan',
        'Lihue': 'magenta'
    }

    # Plotting: 3 rows, 6 columns
    fig, axes = plt.subplots(3, 6, figsize=(36, 18), sharey=True)
    fig.suptitle(f'Daily Departure from Hawaii Five Airports - {interval_minutes} min interval', fontsize=24, y=0.98)
    axes = axes.flatten()

    for i, date in enumerate(target_dates):
        ax = axes[i]
        date_data = grouped[grouped['Flight_Date'] == date]
        weekday = date_data['Weekday'].iloc[0] if not date_data.empty else 'Unknown'
        
        if not date_data.empty:
            pivot_df = date_data.pivot(index='Time_Bin', columns='Airport', values='count').fillna(0)
            pivot_df = pivot_df.reindex(time_bins).fillna(0)
            pivot_df.plot(kind='bar', stacked=True, ax=ax, color=[colors.get(c, 'grey') for c in pivot_df.columns], width=0.8)
        
        ax.set_title(f"{date} ({weekday})", fontsize=14)
        ax.set_xlabel("Time", fontsize=10)
        ax.set_ylabel("Number of Flights", fontsize=10)
        ax.set_ylim(0, y_max)
        
        tick_spacing = 4 if interval_minutes == 30 else 2
        ax.set_xticks(range(0, len(time_bins), tick_spacing))
        ax.set_xticklabels(time_bins[::tick_spacing], rotation=45, ha='right', fontsize=8)
        
        # Only add legend to the first plot
        if i == 0:
            ax.legend(title='Airport', fontsize=8)
        else:
            if ax.get_legend():
                ax.get_legend().remove()

    plt.tight_layout(rect=[0, 0.03, 1, 0.95])
    plt.savefig(output_filename, dpi=300)
    print(f"Saved: {output_filename}")
    plt.close()
    return output_filename

def main():
    csv_path = '../aggregated_hawaii_flights.csv'
    if not os.path.exists(csv_path):
        print(f"Error: {csv_path} not found.")
        return

    # Generate 60 min chart
    file_60min = "combined_60min_18days.png"
    create_18days_chart(csv_path, 60, file_60min)

    # Generate 30 min chart
    file_30min = "combined_30min_18days.png"
    create_18days_chart(csv_path, 30, file_30min)

    # Create Word Document
    doc = Document()
    doc.add_heading('Hawaii Flights Departures', 0)

    doc.add_heading('60 Minute Intervals', level=1)
    doc.add_picture(file_60min, width=Inches(6.5))

    doc.add_heading('30 Minute Intervals', level=1)
    doc.add_picture(file_30min, width=Inches(6.5))

    doc_filename = '../Hawaii_Flights_Charts.docx'
    doc.save(doc_filename)
    print(f"Doc saved as {doc_filename}")

if __name__ == "__main__":
    main()
