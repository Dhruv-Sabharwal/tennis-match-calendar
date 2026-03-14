from flask import Flask, render_template, request, jsonify
import requests
from datetime import datetime, timezone, timedelta
import os
import json

app = Flask(__name__)

# Read API key from file
def get_api_key():
    with open('private/API_KEY.txt', 'r') as f:
        lines = f.readlines()
        for line in lines:
            if line.startswith('Value='):
                return line.split('=')[1].strip()
    return None

API_KEY = get_api_key()
BASE_URL = "https://tennisapi1.p.rapidapi.com/api/tennis"
HEADERS = {
    "X-RapidAPI-Key": API_KEY,
    "X-RapidAPI-Host": "tennisapi1.p.rapidapi.com"
}

def convert_timestamp_to_est(timestamp):
    """Convert Unix timestamp to EST timezone"""
    if timestamp:
        dt = datetime.fromtimestamp(timestamp, tz=timezone.utc)
        est = dt - timedelta(hours=4)  # EST is UTC-4 (due to DST)
        return est.strftime("%I:%M %p EST")
    return "TBD"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/tournaments/<date>')
def get_tournaments(date):
    """Get ATP tournaments for a specific date and save essential data to JSON file"""
    try:
        # Parse date (assuming format: YYYY-MM-DD)
        year, month, day = date.split('-')
        url = f"{BASE_URL}/calendar/{day}/{month}/{year}/categories"
        
        print(f"Fetching URL: {url}")
        response = requests.get(url, headers=HEADERS)
        response.raise_for_status()
        
        data = response.json()
        
        # Extract ATP tournaments
        atp_tournaments = []
        found_atp_category = False
        essential_tournaments_data = {}
        
        for category in data.get('categories', []):
            if category.get('category', {}).get('name') == 'ATP':
                found_atp_category = True
                tournament_ids = category.get('uniqueTournamentIds', [])
                total_events = category.get('totalEvents', 0)
                
                print(f"Found ATP category with {total_events} events and {len(tournament_ids)} tournaments")
                print(f"Tournament IDs: {tournament_ids}")
                
                for tournament_id in tournament_ids:
                    try:
                        # Get tournament details
                        tournament_url = f"{BASE_URL}/tournament/{tournament_id}/schedules/{day}/{month}/{year}"
                        print(f"Fetching URL: {tournament_url}")
                        tournament_response = requests.get(tournament_url, headers=HEADERS)
                        if tournament_response.status_code == 200:
                            tournament_data = tournament_response.json()
                            if tournament_data.get('events'):
                                # Extract only essential data needed for the app
                                essential_events = []
                                for event in tournament_data['events']:
                                    essential_event = {
                                        'id': event['id'],
                                        'tournament': {
                                            'name': event['tournament']['name'],
                                            'slug': event['tournament']['slug']
                                        },
                                        'homeTeam': {
                                            'id': event['homeTeam']['id'],
                                            'name': event['homeTeam']['name'],
                                            'ranking': event['homeTeam'].get('ranking', 'N/A'),
                                            'country': event['homeTeam'].get('country', {})
                                        },
                                        'awayTeam': {
                                            'id': event['awayTeam']['id'],
                                            'name': event['awayTeam']['name'],
                                            'ranking': event['awayTeam'].get('ranking', 'N/A'),
                                            'country': event['awayTeam'].get('country', {})
                                        },
                                        'startTimestamp': event.get('startTimestamp'),
                                        'status': {
                                            'description': event['status']['description']
                                        },
                                        'homeScore': event.get('homeScore', {}),
                                        'awayScore': event.get('awayScore', {}),
                                        'winnerCode': event.get('winnerCode')
                                    }
                                    essential_events.append(essential_event)
                                
                                # Store essential tournament data
                                essential_tournaments_data[str(tournament_id)] = {
                                    'events': essential_events
                                }
                                
                                # Get tournament info for the response
                                event = tournament_data['events'][0]
                                tournament_info = {
                                    'id': tournament_id,
                                    'name': event['tournament']['name'],
                                    'slug': event['tournament']['slug']
                                }
                                atp_tournaments.append(tournament_info)
                                
                    except Exception as e:
                        print(f"Error fetching tournament {tournament_id}: {e}")
                        continue
        
        # Save essential tournament data to JSON file in data folder
        if essential_tournaments_data:
            # Create data directory if it doesn't exist
            os.makedirs('data', exist_ok=True)
            filename = f'data/tournaments_{date}.json'
            with open(filename, 'w') as f:
                json.dump(essential_tournaments_data, f, indent=2)
            print(f"Saved essential tournament data to {filename}")
        
        if not found_atp_category:
            return jsonify({
                'tournaments': [], 
                'message': f'No ATP tennis events found for {date}. Try a different date like March 3, 2026.'
            })
        
        return jsonify({'tournaments': atp_tournaments})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/matches/<tournament_id>/<date>')
def get_matches(tournament_id, date):
    """Get matches for a specific tournament and date using essential JSON data"""
    try:
        # Load tournament data from JSON file in data folder
        filename = f'data/tournaments_{date}.json'
        try:
            with open(filename, 'r') as f:
                essential_tournaments_data = json.load(f)
            print(f"Loaded tournament data from {filename}")
        except FileNotFoundError:
            return jsonify({'error': f'Tournament data file not found. Please search for tournaments on {date} first.'}), 404
        
        # Get specific tournament data
        tournament_data = essential_tournaments_data.get(str(tournament_id))
        if not tournament_data:
            return jsonify({'error': f'Tournament {tournament_id} not found in data for {date}.'}), 404
        
        matches = []
        for event in tournament_data.get('events', []):
            match = {
                'id': event['id'],
                'home_player': event['homeTeam']['name'],
                'home_player_id': event['homeTeam']['id'],
                'home_ranking': event['homeTeam'].get('ranking', 'N/A'),
                'home_country': event['homeTeam'].get('country', {}),
                'away_player': event['awayTeam']['name'],
                'away_player_id': event['awayTeam']['id'],
                'away_ranking': event['awayTeam'].get('ranking', 'N/A'),
                'away_country': event['awayTeam'].get('country', {}),
                'time': convert_timestamp_to_est(event.get('startTimestamp')),
                'status': event['status']['description'],
                'home_score': event.get('homeScore', {}),
                'away_score': event.get('awayScore', {}),
                'winner': event.get('winnerCode')
            }
            matches.append(match)
        
        return jsonify({'matches': matches})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
