#!/bin/bash
"""
Bash script to activate virtual environment and run top matches extraction
Usage: ./run_top_matches.sh [date]
Example: ./run_top_matches.sh 2026-03-14
"""

# Check if date argument is provided
if [ $# -eq 0 ]; then
    echo "Error: Please provide a date"
    echo "Usage: ./run_top_matches.sh YYYY-MM-DD"
    echo "Example: ./run_top_matches.sh 2026-03-14"
    exit 1
fi

DATE=$1

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

echo "=== ATP Tennis Top Matches Extraction ==="
echo "Date: $DATE"
echo "Project Directory: $PROJECT_DIR"
echo ""

# Activate virtual environment and run the script
cd "$PROJECT_DIR"
source venv/bin/activate
python scripts/extract_top_matches.py "$DATE"

# Check if script ran successfully
if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Top matches extraction completed successfully!"
    echo "📁 Check data/top_matches_$DATE.json for results"
else
    echo ""
    echo "❌ Error occurred during extraction"
    exit 1
fi
