#!/usr/bin/env python3
"""
Script to extract top (must-watch) ATP matches for a given date.
Filters for matches with average player ranking <= 15 that haven't started yet.
"""

import json
import os
import sys
import requests
from datetime import datetime, timezone, timedelta

# Add project root to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

# Also import directly in case config/utils are not available
try:
    from config import BASE_URL, HEADERS
    from utils import convert_timestamp_to_est, save_json_data, load_json_data, ensure_data_directory
except ImportError:
    # Fallback definitions if modules aren't available
    BASE_URL = "https://tennisapi1.p.rapidapi.com/api/tennis"
    
    def get_api_key():
        """Read API key from file"""
        # Use absolute path since script runs from scripts/ directory
        api_key_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'private', 'API_KEY.txt')
        with open(api_key_path, 'r') as f:
            lines = f.readlines()
            for line in lines:
                if line.startswith('Value='):
                    return line.split('=')[1].strip()
        return None
    
    HEADERS = {
        "X-RapidAPI-Key": get_api_key(),
        "X-RapidAPI-Host": "tennisapi1.p.rapidapi.com"
    }
    
    def convert_timestamp_to_est(timestamp):
        """Convert Unix timestamp to EST timezone"""
        if timestamp:
            dt = datetime.fromtimestamp(timestamp, tz=timezone.utc)
            est = dt - timedelta(hours=4)  # EST is UTC-4 (due to DST)
            return est.strftime("%I:%M %p EST")
        return "TBD"

def get_api_key():
    """Read API key from file"""
    with open('../private/API_KEY.txt', 'r') as f:
        lines = f.readlines()
        for line in lines:
            if line.startswith('Value='):
                return line.split('=')[1].strip()
    return None

def get_tournaments_for_date(date):
    """Get ATP tournaments for a specific date"""
    year, month, day = date.split('-')
    url = f"{BASE_URL}/calendar/{day}/{month}/{year}/categories"
    
    try:
        response = requests.get(url, headers=HEADERS)
        response.raise_for_status()
        
        data = response.json()
        atp_tournaments = []
        
        for category in data.get('categories', []):
            if category.get('category', {}).get('name') == 'ATP':
                tournament_ids = category.get('uniqueTournamentIds', [])
                
                for tournament_id in tournament_ids:
                    tournament_data = get_tournament_details(tournament_id, date)
                    if tournament_data and tournament_data.get('events'):
                        event = tournament_data['events'][0]
                        tournament_info = {
                            'id': tournament_id,
                            'name': event['tournament']['name'],
                            'slug': event['tournament']['slug']
                        }
                        atp_tournaments.append(tournament_info)
        
        return atp_tournaments
        
    except Exception as e:
        print(f"Error fetching tournaments: {e}")
        return []

def get_tournament_details(tournament_id, date):
    """Get detailed tournament information"""
    year, month, day = date.split('-')
    url = f"{BASE_URL}/tournament/{tournament_id}/schedules/{day}/{month}/{year}"
    
    try:
        response = requests.get(url, headers=HEADERS)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"Error fetching tournament {tournament_id}: {e}")
        return None

def is_top_match(match):
    """Determine if a match is a top match (avg ranking <= 15)"""
    home_rank = match['homeTeam'].get('ranking', 'N/A')
    away_rank = match['awayTeam'].get('ranking', 'N/A')
    
    # Handle N/A rankings
    if home_rank == 'N/A' or away_rank == 'N/A':
        return False
    
    try:
        home_rank_num = int(home_rank)
        away_rank_num = int(away_rank)
        avg_rank = (home_rank_num + away_rank_num) / 2
        return avg_rank <= 15
    except (ValueError, TypeError):
        return False

def is_upcoming_match(match):
    """Check if match hasn't started yet"""
    status = match.get('status', {}).get('description', '').lower()
    return status in ['not started', 'scheduled']

def extract_top_matches(date):
    """Extract top matches for a given date"""
    print(f"Extracting top matches for {date}...")
    
    # Get tournaments for the date
    tournaments = get_tournaments_for_date(date)
    if not tournaments:
        print("No tournaments found")
        return []
    
    top_matches = []
    
    # Process each tournament
    for tournament in tournaments:
        tournament_name = tournament['name']
        
        # Get tournament details
        tournament_data = get_tournament_details(tournament['id'], date)
        if tournament_data and tournament_data.get('events'):
            
            # Find top matches in this tournament
            for match in tournament_data['events']:
                if is_top_match(match) and is_upcoming_match(match):
                    # Extract player info
                    home_player = match['homeTeam']
                    away_player = match['awayTeam']
                    
                    # Create match data for calendar
                    match_data = {
                        'tournament_name': tournament_name,
                        'player1_name': home_player['name'],
                        'player1_ranking': home_player.get('ranking', 'N/A'),
                        'player1_country': home_player.get('country', {}).get('alpha2', 'Unknown'),
                        'player2_name': away_player['name'],
                        'player2_ranking': away_player.get('ranking', 'N/A'),
                        'player2_country': away_player.get('country', {}).get('alpha2', 'Unknown'),
                        'date': date,
                        'time': convert_timestamp_to_est(match.get('startTimestamp')),
                        'match_id': match['id'],
                        'avg_ranking': (int(home_player.get('ranking', 999)) + int(away_player.get('ranking', 999))) / 2
                    }
                    
                    top_matches.append(match_data)
                    print(f"Found top match: {match_data['player1_name']} vs {match_data['player2_name']} (avg rank: {match_data['avg_ranking']:.1f})")
    
    return top_matches

def save_top_matches(top_matches, date):
    """Save top matches to JSON file"""
    if not top_matches:
        print(f"No top matches found for {date}")
        return
    
    # Sort by average ranking (best matches first)
    top_matches.sort(key=lambda x: x['avg_ranking'])
    
    # Save to file
    filename = f'data/top_matches_{date}.json'
    with open(filename, 'w') as f:
        json.dump(top_matches, f, indent=2)
    
    print(f"Saved {len(top_matches)} top matches to {filename}")
    
    # Print summary
    print(f"\n=== TOP MATCHES SUMMARY FOR {date} ===")
    for i, match in enumerate(top_matches[:10], 1):  # Show top 10
        print(f"{i}. {match['player1_name']} (#{match['player1_ranking']}) vs {match['player2_name']} (#{match['player2_ranking']})")
        print(f"   Tournament: {match['tournament_name']}")
        print(f"   Time: {match['time']}")
        print(f"   Average Rank: {match['avg_ranking']:.1f}")
        print()

def main():
    """Main function to run the extraction"""
    import sys
    
    if len(sys.argv) != 2:
        print("Usage: python extract_top_matches.py <date>")
        print("Example: python extract_top_matches.py 2026-03-15")
        sys.exit(1)
    
    date = sys.argv[1]
    
    # Validate date format
    try:
        datetime.strptime(date, '%Y-%m-%d')
    except ValueError:
        print("Error: Date must be in YYYY-MM-DD format")
        sys.exit(1)
    
    # Extract and save top matches
    top_matches = extract_top_matches(date)
    save_top_matches(top_matches, date)

if __name__ == '__main__':
    main()
