"""
Configuration file for ATP Tennis Matches App
"""

import os

def get_api_key():
    """Read API key from file"""
    with open('private/API_KEY.txt', 'r') as f:
        lines = f.readlines()
        for line in lines:
            if line.startswith('Value='):
                return line.split('=')[1].strip()
    return None

# API Configuration
API_KEY = get_api_key()
BASE_URL = "https://tennisapi1.p.rapidapi.com/api/tennis"
HEADERS = {
    "X-RapidAPI-Key": API_KEY,
    "X-RapidAPI-Host": "tennisapi1.p.rapidapi.com"
}

# App Configuration
DATA_DIR = 'data'
TEMPLATES_DIR = 'templates'
