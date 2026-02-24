import pandas as pd
import json
import os

def create_dashboard(csv_path, output_html):
    if not os.path.exists(csv_path):
        print("CSV not found.")
        return

    df = pd.read_csv(csv_path)
    # Fill NaN for JSON compatibility
    df = df.fillna("")
    
    # Convert data to a list of dicts for the frontend
    flights_json = df.to_dict(orient='records')
    
    html_template = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Hawaii Flight Network Dashboard</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&family=Outfit:wght@400;700&display=swap" rel="stylesheet">
    <style>
        :root {{
            --primary: #00d2ff;
            --secondary: #3a7bd5;
            --bg: #0f172a;
            --card-bg: rgba(30, 41, 59, 0.7);
            --text: #f8fafc;
            --accent: #f43f5e;
            --glass: rgba(255, 255, 255, 0.05);
        }}

        * {{
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }}

        body {{
            font-family: 'Inter', sans-serif;
            background: radial-gradient(circle at top right, #1e293b, #0f172a);
            color: var(--text);
            min-height: 100vh;
            padding: 2rem;
            line-height: 1.6;
        }}

        .container {{
            max-width: 1400px;
            margin: 0 auto;
        }}

        header {{
            text-align: center;
            margin-bottom: 3rem;
            animation: fadeInDown 0.8s ease-out;
        }}

        h1 {{
            font-family: 'Outfit', sans-serif;
            font-size: 3rem;
            background: linear-gradient(to right, var(--primary), var(--secondary));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 0.5rem;
        }}

        .subtitle {{
            color: #94a3b8;
            font-size: 1.1rem;
        }}

        /* Filters & Search */
        .controls {{
            display: flex;
            gap: 1rem;
            margin-bottom: 2rem;
            flex-wrap: wrap;
            background: var(--card-bg);
            padding: 1.5rem;
            border-radius: 1rem;
            backdrop-filter: blur(12px);
            border: 1px solid var(--glass);
            box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.3);
            animation: fadeInUp 0.8s ease-out;
        }}

        input, select {{
            background: rgba(15, 23, 42, 0.6);
            border: 1px solid var(--glass);
            color: white;
            padding: 0.8rem 1.2rem;
            border-radius: 0.5rem;
            font-size: 1rem;
            outline: none;
            transition: all 0.3s;
        }}

        input:focus {{
            border-color: var(--primary);
            box-shadow: 0 0 0 2px rgba(0, 210, 255, 0.2);
        }}

        .search-box {{
            flex: 1;
            min-width: 300px;
        }}

        /* Table Design */
        .table-container {{
            background: var(--card-bg);
            border-radius: 1rem;
            overflow-x: auto;
            backdrop-filter: blur(12px);
            border: 1px solid var(--glass);
            box-shadow: 0 20px 50px rgba(0, 0, 0, 0.4);
            animation: fadeInUp 1s ease-out;
        }}

        table {{
            width: 100%;
            border-collapse: collapse;
            text-align: left;
        }}

        th {{
            background: rgba(255, 255, 255, 0.05);
            padding: 1.2rem;
            font-weight: 600;
            color: var(--primary);
            text-transform: uppercase;
            font-size: 0.85rem;
            letter-spacing: 0.05em;
        }}

        td {{
            padding: 1rem 1.2rem;
            border-bottom: 1px solid var(--glass);
            font-size: 0.95rem;
        }}

        tr:hover td {{
            background: rgba(255, 255, 255, 0.02);
        }}

        .badge {{
            padding: 0.25rem 0.6rem;
            border-radius: 0.4rem;
            font-size: 0.8rem;
            font-weight: 700;
        }}

        .airline {{ background: var(--secondary); color: white; }}
        .origin {{ background: #10b981; color: white; }}
        .sched {{ color: #94a3b8; }}
        .updated {{ color: var(--primary); font-weight: 600; }}

        .stats {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 1.5rem;
            margin-bottom: 2rem;
        }}

        .stat-card {{
            background: var(--card-bg);
            padding: 1.5rem;
            border-radius: 1rem;
            border: 1px solid var(--glass);
            text-align: center;
        }}

        .stat-card h3 {{
            color: #94a3b8;
            font-size: 0.9rem;
            margin-bottom: 0.5rem;
        }}

        .stat-card p {{
            font-size: 2rem;
            font-weight: 700;
            color: white;
            font-family: 'Outfit', sans-serif;
        }}

        @keyframes fadeInDown {{
            from {{ opacity: 0; transform: translateY(-20px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}

        @keyframes fadeInUp {{
            from {{ opacity: 0; transform: translateY(20px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}

        ::-webkit-scrollbar {{
            width: 8px;
        }}
        ::-webkit-scrollbar-track {{
            background: var(--bg);
        }}
        ::-webkit-scrollbar-thumb {{
            background: var(--secondary);
            border-radius: 4px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>Hawaii Flight Board</h1>
            <p class="subtitle">Real-time Network Analysis Data | July 2024</p>
        </header>

        <div class="stats">
            <div class="stat-card">
                <h3>Total Flights</h3>
                <p id="total-count">0</p>
            </div>
            <div class="stat-card">
                <h3>Active Airports</h3>
                <p id="airport-count">5</p>
            </div>
            <div class="stat-card">
                <h3>Airlines</h3>
                <p id="airline-count">0</p>
            </div>
        </div>

        <div class="controls">
            <input type="text" id="searchInput" class="search-box" placeholder="Search by flight number, destination, or airline...">
            <select id="originFilter">
                <option value="">All Origin Airports</option>
                <option value="PHNL">Honolulu (PHNL)</option>
                <option value="PHOG">Kahului (PHOG)</option>
                <option value="PHKO">Kona (PHKO)</option>
                <option value="PHLI">Lihue (PHLI)</option>
                <option value="PHTO">Hilo (PHTO)</option>
            </select>
            <select id="dateFilter">
                <option value="">All Dates</option>
            </select>
        </div>

        <div class="table-container">
            <table>
                <thead>
                    <tr>
                        <th>Date</th>
                        <th>Airline</th>
                        <th>Flight</th>
                        <th>Origin</th>
                        <th>Destination</th>
                        <th>Scheduled</th>
                        <th>Actual/Updated</th>
                    </tr>
                </thead>
                <tbody id="flightData">
                    <!-- Data injected by JS -->
                </tbody>
            </table>
        </div>
    </div>

    <script>
        const data = {json.dumps(flights_json)};
        
        const tableBody = document.getElementById('flightData');
        const searchInput = document.getElementById('searchInput');
        const originFilter = document.getElementById('originFilter');
        const dateFilter = document.getElementById('dateFilter');

        // Populate Date Filter
        const dates = [...new Set(data.map(f => f.Flight_Date))].sort();
        dates.forEach(date => {{
            const opt = document.createElement('option');
            opt.value = date;
            opt.textContent = date;
            dateFilter.appendChild(opt);
        }});

        // Stats
        document.getElementById('total-count').textContent = data.length.toLocaleString();
        document.getElementById('airline-count').textContent = new Set(data.map(f => f.Airline)).size;

        function renderTable(filterData, page = 1) {{
            const pageSize = 100;
            const start = (page - 1) * pageSize;
            const end = start + pageSize;
            const pageData = filterData.slice(start, end);

            if (page === 1) tableBody.innerHTML = '';
            
            pageData.forEach(f => {{
                const row = document.createElement('tr');
                row.innerHTML = `
                    <td>${{f.Flight_Date}}</td>
                    <td><span class="badge airline">${{f.Airline}}</span></td>
                    <td style="font-weight:600">${{f.Flight}}</td>
                    <td><span class="badge origin">${{f.Origin_ICAO}}</span></td>
                    <td>${{f.To}}</td>
                    <td class="sched">${{f.Sched.}}</td>
                    <td class="updated">${{f.Updated || f.Sched.}}</td>
                `;
                tableBody.appendChild(row);
            }});

            // Load more button logic
            const existingBtn = document.getElementById('loadMoreBtn');
            if (existingBtn) existingBtn.remove();

            if (filterData.length > end) {{
                const btnRow = document.createElement('tr');
                btnRow.id = 'loadMoreRow';
                btnRow.innerHTML = `<td colspan="7" style="text-align:center; padding: 2rem;">
                    <button id="loadMoreBtn" style="
                        background: var(--secondary); 
                        color: white; 
                        border: none; 
                        padding: 0.8rem 2rem; 
                        border-radius: 2rem; 
                        cursor: pointer;
                        font-weight: 600;
                        transition: transform 0.2s;
                    " onmouseover="this.style.transform='scale(1.05)'" onmouseout="this.style.transform='scale(1)'">
                        Load More Flights (${{filterData.length - end}} remaining)
                    </button>
                </td>`;
                tableBody.appendChild(btnRow);
                document.getElementById('loadMoreBtn').onclick = () => renderTable(filterData, page + 1);
            }}
        }}

        function applyFilters() {{
            const search = searchInput.value.toLowerCase();
            const origin = originFilter.value;
            const date = dateFilter.value;

            const filtered = data.filter(f => {{
                const matchesSearch = 
                    f.Flight.toLowerCase().includes(search) || 
                    f.To.toLowerCase().includes(search) || 
                    f.Airline.toLowerCase().includes(search);
                const matchesOrigin = origin === "" || f.Origin_ICAO === origin;
                const matchesDate = date === "" || f.Flight_Date === date;
                
                return matchesSearch && matchesOrigin && matchesDate;
            }});

            renderTable(filtered, 1);
        }}

        searchInput.addEventListener('input', applyFilters);
        originFilter.addEventListener('change', applyFilters);
        dateFilter.addEventListener('change', applyFilters);

        // Initial Render
        renderTable(data);
    </script>
</body>
</html>
    """
    
    with open(output_html, 'w', encoding='utf-8') as f:
        f.write(html_template)
    print(f"Dashboard generated at: {output_html}")

if __name__ == "__main__":
    csv = r'C:\Users\pengy\OneDrive\Desktop\Hawaii\Data\aggregated_hawaii_flights.csv'
    output = r'C:\Users\pengy\OneDrive\Desktop\Hawaii\flight_dashboard.html'
    create_dashboard(csv, output)
