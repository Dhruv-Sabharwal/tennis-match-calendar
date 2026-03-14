# ATP Tennis Matches Web App

A simple web application to display ATP tennis matches by date. Search for tournaments on a specific date and view detailed match information including players, rankings, and match times in EST.

## Features

- **Date Search**: Search for ATP tournaments by date
- **Tournament Display**: View all ATP tournaments scheduled for the selected date
- **Match Details**: See detailed match information including:
  - Player names and rankings
  - Match times in EST timezone
  - Live scores and match status
  - Winner indicators
- **Modern UI**: Clean, responsive design using Tailwind CSS

## Requirements

- Python 3.7+
- pip package manager

## Installation

1. Create and activate the virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate
```

2. Install the required dependencies:
```bash
pip install -r requirements.txt
```

3. Run the Flask application:
```bash
python app.py
```

4. Open your web browser and navigate to:
```
http://localhost:5000
```

## Quick Start

For a single command to start the app (after initial setup):
```bash
cd "/Users/dhruv/Desktop/coding_projects/python/atp tennis api" && source venv/bin/activate && python app.py
```

## Usage

1. **Select a Date**: Use the date picker to choose the date you want to view matches for, or click "Today" for today's matches
2. **Search Tournaments**: Click "Search Tournaments" to find all ATP tournaments scheduled for that date
3. **View Matches**: Click on any tournament card to see all matches for that tournament
4. **Match Information**: Each match displays:
   - Player names with their world rankings
   - Match start time in EST
   - Current score (if in progress or completed)
   - Match status (Not started, In progress, Ended)
   - Winner indicator (🏆) for completed matches

## API Integration

The application uses the RapidAPI Tennis API to fetch real-time tennis data. The API key is stored in the `API_KEY.txt` file and is automatically read by the application.

## File Structure

```
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── templates/
│   └── index.html        # HTML template with Tailwind CSS
├── API_KEY.txt           # RapidAPI key (do not modify)
├── Sample_API.txt        # API documentation (do not modify)
└── README.md            # This file
```

## Timezone Information

All match times are displayed in Eastern Standard Time (EST, UTC-4). The application converts Unix timestamps from the API to EST format for easy viewing.

## Technical Details

- **Backend**: Flask web framework
- **Frontend**: HTML5 with Tailwind CSS for styling
- **API**: RapidAPI Tennis API
- **Timezone**: EST conversion from Unix timestamps
- **Data Format**: JSON responses from API

## Troubleshooting

- If you see "No ATP tournaments found for this date", try selecting a different date as there may not be any ATP matches scheduled
- Ensure your API key in `API_KEY.txt` is valid and not expired
- Check your internet connection if the app fails to load data
