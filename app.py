"""
Refactored ATP Tennis Matches Web App
Better code structure with separated concerns
"""

from flask import Flask, render_template, request, jsonify
from api_service import TennisAPIService
from utils import get_country_flag, is_must_watch_match
import os

app = Flask(__name__)

# Initialize API service
api_service = TennisAPIService()

@app.route('/')
def index():
    """Render main page"""
    return render_template('index.html')

@app.route('/api/tournaments/<date>')
def get_tournaments(date):
    """Get ATP tournaments for a specific date"""
    try:
        result = api_service.get_tournaments_for_date(date)
        
        if 'error' in result:
            return jsonify(result), 500
        
        # Save tournament data to cache
        if result.get('tournaments'):
            tournaments_data = {}
            for tournament in result['tournaments']:
                tournament_details = api_service.get_tournament_details(tournament['id'], date)
                if tournament_details:
                    essential_events = api_service.extract_essential_data(tournament_details)
                    tournaments_data[str(tournament['id'])] = {
                        'events': essential_events
                    }
            
            api_service.save_tournament_data(date, tournaments_data)
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/matches/<tournament_id>/<date>')
def get_matches(tournament_id, date):
    """Get matches for a specific tournament and date"""
    try:
        result = api_service.get_matches_for_tournament(tournament_id, date)
        
        if 'error' in result:
            return jsonify(result), 404
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
