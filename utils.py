"""
Utility functions for ATP Tennis Matches App
"""

import json
import os
from datetime import datetime, timezone, timedelta

def convert_timestamp_to_est(timestamp):
    """Convert Unix timestamp to EST timezone"""
    if timestamp:
        dt = datetime.fromtimestamp(timestamp, tz=timezone.utc)
        est = dt - timedelta(hours=4)  # EST is UTC-4 (due to DST)
        return est.strftime("%I:%M %p EST")
    return "TBD"

def get_country_flag(country):
    """Get country flag emoji from country data"""
    if not country or not country.get('alpha2'):
        return ''
    
    flag_emojis = {
        'US': '🇺🇸', 'GB': '🇬🇧', 'FR': '🇫🇷', 'ES': '🇪🇸', 'IT': '🇮🇹',
        'DE': '🇩🇪', 'RU': '🇷🇺', 'AU': '🇦🇺', 'CA': '🇨🇦', 'BR': '🇧🇷',
        'AR': '🇦🇷', 'CH': '🇨🇭', 'JP': '🇯🇵', 'CN': '🇨🇳', 'IN': '🇮🇳',
        'ZA': '🇿🇦', 'MX': '🇲🇽', 'NL': '🇳🇱', 'BE': '🇧🇪', 'AT': '🇦🇹',
        'CZ': '🇨🇿', 'PL': '🇵🇱', 'SE': '🇸🇪', 'DK': '🇩🇰', 'NO': '🇳🇴',
        'FI': '🇫🇮', 'GR': '🇬🇷', 'PT': '🇵🇹', 'TR': '🇹🇷', 'IL': '🇮🇱',
        'EG': '🇪🇬', 'MA': '🇲🇦', 'NG': '🇳🇬', 'KE': '🇰🇪', 'TH': '🇹🇭',
        'SG': '🇸🇬', 'MY': '🇲🇾', 'PH': '🇵🇭', 'NZ': '🇳🇿', 'KZ': '🇰🇿'
    }
    
    country_code = country.get('alpha2', '')
    return flag_emojis.get(country_code, '🏳️')

def is_must_watch_match(home_ranking, away_ranking):
    """Determine if a match is a must-watch match"""
    try:
        home_rank = int(home_ranking) if home_ranking != 'N/A' else 999
        away_rank = int(away_ranking) if away_ranking != 'N/A' else 999
        avg_rank = (home_rank + away_rank) / 2
        return avg_rank <= 15
    except (ValueError, TypeError):
        return False

def ensure_data_directory():
    """Ensure data directory exists"""
    os.makedirs('data', exist_ok=True)

def save_json_data(data, filename):
    """Save data to JSON file with proper formatting"""
    with open(filename, 'w') as f:
        json.dump(data, f, indent=2)

def load_json_data(filename):
    """Load data from JSON file"""
    try:
        with open(filename, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return None
