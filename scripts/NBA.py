import requests
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from datetime import datetime, timedelta, timezone

# Actual endpoint URL and references hidden for privacy

# Establish the Central Time Zone rules
try:
    from zoneinfo import ZoneInfo
    central_tz = ZoneInfo("America/Chicago")
except (ImportError, Exception):
    import pytz
    central_tz = pytz.timezone("America/Chicago")

def fetch_sportssite_week_data():
    all_events = []
    # Determine today's date in Central Time (or system local time)
    base_date = datetime.now(central_tz).date()
    
    # Loop over a 7-day window starting from today
    for i in range(7):
        target_date = base_date + timedelta(days=i)
        today = target_date.strftime("%Y%m%d")
        
        url = f"https://site/endpoint/dates={today}" # Actual endpoint site URL protected for privacy
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        print(f"Fetching data for date: {today}...")
        response = requests.get(url, headers=headers)
        if response.status_code != 200:
            print(f"Failed to retrieve data for {today}. HTTP Status code: {response.status_code}")
            continue
            
        json_data = response.json()
        if json_data and 'events' in json_data:
            all_events.extend(json_data['events'])
            
    # Return a combined dictionary structure matching the expected format
    return {"events": all_events}

def process_and_export_to_excel(json_data, filename="allSportsDataPulls/NBA.xlsx"):
    if not json_data or 'events' not in json_data:
        print("No valid event data found in the JSON.")
        return

    events = json_data['events']
    
    # 1. Initialize the Excel Workbook and Sheet
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "NBA"
    
    headers = [
        "Visitor", 
        "Home", 
        "Date", 
        "League", 
        "TV_Network", 
        "Ranked", 
        "Gender", 
        "Start_Time", 
        "End_Time"
    ]
    ws.append(headers)
    
    # Apply styling to headers
    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)
    for col_num in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_num)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")
        
    row_num = 2
    for event in events:
        raw_date = event.get('date', 'N/A')
        game_date = None
        start_time = None
        end_time = None
        
        if raw_date != 'N/A':
            try:
                # Parse UTC and convert to Central Time
                parsed_date = datetime.strptime(raw_date, "%Y-%m-%dT%H:%MZ")
                parsed_date = parsed_date.replace(tzinfo=timezone.utc)
                central_date = parsed_date.astimezone(central_tz)
                
                # Extract actual Date and Time objects instead of formatted strings
                game_date = central_date.date()
                start_time = central_date.time()
                # Calculate End Time as 3 hours 15 minutes after Start Time in Central Time
                end_time = (central_date + timedelta(hours=2, minutes=30)).time()
            except ValueError:
                pass
        
        visitor_team = "N/A"
        home_team = "N/A"
        tv_network = "N/A"
        
        competitions = event.get('competitions', [])
        if competitions:
            competition = competitions[0]
            
            competitors = competition.get('competitors', [])
            for competitor in competitors:
                # Pull team mascot name ('name') instead of city name ('location')
                team_name = competitor.get('team', {}).get('name', 'Unknown Team')
                
                if competitor.get('homeAway') == 'home':
                    home_team = team_name
                else:
                    visitor_team = team_name
                    
            broadcasts = competition.get('broadcasts', [])
            if broadcasts:
                names = broadcasts[0].get('names', [])
                if names:
                    tv_network = ", ".join(names)
                    
        # 2. Write the row to Excel
        ws.append([
            visitor_team,
            home_team,
            game_date if game_date else raw_date,
            "NBA",
            tv_network,
            "Y",
            "M",
            start_time if start_time else "N/A",
            end_time if end_time else "N/A"
        ])
        
        # 3. Apply native Excel Date and Time formats to the specific cells
        if game_date:
            ws.cell(row=row_num, column=3).number_format = 'yyyy-mm-dd'    # Date
        if start_time:
            ws.cell(row=row_num, column=8).number_format = 'h:mm AM/PM'  # Start_Time
        if end_time:
            ws.cell(row=row_num, column=9).number_format = 'h:mm AM/PM'  # End_Time
            
        row_num += 1
        
    # Auto-adjust column widths for readability
    for col in ws.columns:
        max_length = 0
        col_letter = col[0].column_letter
        for cell in col:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except Exception:
                pass
        ws.column_dimensions[col_letter].width = max_length + 2

    # 4. Save the actual .xlsx file
    wb.save(filename)
    print(f"Success! Exported {len(events)} broadcast schedules across 7 days to '{filename}'.")

if __name__ == "__main__":
    print("Fetching live 7-day data from sportssite NBA API...")
    data = fetch_sportssite_week_data()
    
    if data:
        process_and_export_to_excel(data)
