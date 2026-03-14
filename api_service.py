"""
API Service for ATP Tennis Matches App
Handles all API interactions and data fetching with comprehensive audit logging
"""

import requests
import json
import os
import time
from datetime import datetime, timezone, timedelta
from config import BASE_URL, HEADERS, DATA_DIR
from utils import convert_timestamp_to_est, save_json_data, load_json_data, ensure_data_directory

class TennisAPIService:
    """Service class for handling tennis API operations with simple audit logging"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(HEADERS)
    
    def _log_api_call(self, method, url, response_code=None, error=None):
        """Log API call for audit purposes (console only)"""
        # Simple console logging without counters
        print(f"[API CALL] {datetime.now().strftime('%H:%M:%S')} - {method.upper()}")
        print(f"  URL: {url}")
        if response_code:
            print(f"  Status: {response_code}")
        if error:
            print(f"  Error: {error}")
        print("-" * 40)
    
    def get_tournaments_for_date(self, date):
        """Get ATP tournaments for a specific date"""
        year, month, day = date.split('-')
        url = f"{BASE_URL}/calendar/{day}/{month}/{year}/categories"
        
        try:
            response = self.session.get(url)
            self._log_api_call("GET", url, response.status_code)
            response.raise_for_status()
            
            data = response.json()
            atp_tournaments = []
            
            for category in data.get('categories', []):
                if category.get('category', {}).get('name') == 'ATP':
                    tournament_ids = category.get('uniqueTournamentIds', [])
                    
                    for tournament_id in tournament_ids:
                        tournament_data = self.get_tournament_details(tournament_id, date)
                        if tournament_data and tournament_data.get('events'):
                            event = tournament_data['events'][0]
                            tournament_info = {
                                'id': tournament_id,
                                'name': event['tournament']['name'],
                                'slug': event['tournament']['slug']
                            }
                            atp_tournaments.append(tournament_info)
            
            return {'tournaments': atp_tournaments}
            
        except Exception as e:
            self._log_api_call("GET", url, error=str(e))
            return {'error': str(e)}
    
    def get_tournament_details(self, tournament_id, date):
        """Get detailed tournament information"""
        year, month, day = date.split('-')
        url = f"{BASE_URL}/tournament/{tournament_id}/schedules/{day}/{month}/{year}"
        
        try:
            response = self.session.get(url)
            self._log_api_call("GET", url, response.status_code)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            self._log_api_call("GET", url, error=str(e))
            return None
    
    def get_matches_for_tournament(self, tournament_id, date):
        """Get matches for a specific tournament using cached data"""
        filename = f"{DATA_DIR}/tournaments_{date}.json"
        tournament_data = load_json_data(filename)
        
        if not tournament_data:
            return {'error': f'Tournament data not found. Please search for tournaments on {date} first.'}
        
        tournament_info = tournament_data.get(str(tournament_id))
        if not tournament_info:
            return {'error': f'Tournament {tournament_id} not found in data for {date}.'}
        
        matches = []
        for event in tournament_info.get('events', []):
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
        
        return {'matches': matches}
    
    def save_tournament_data(self, date, tournaments_data):
        """Save tournament data to JSON file"""
        ensure_data_directory()
        filename = f"{DATA_DIR}/tournaments_{date}.json"
        save_json_data(tournaments_data, filename)
        print(f"Saved tournament data to {filename}")
    
    def extract_essential_data(self, tournament_data):
        """Extract only essential data needed for the app"""
        essential_events = []
        
        for event in tournament_data.get('events', []):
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
        
        return essential_events
