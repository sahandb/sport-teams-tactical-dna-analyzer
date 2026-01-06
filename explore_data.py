"""
Quick script to explore StatsBomb data structure
"""

import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent))

from src.data_processing import load_competitions, load_matches, get_all_matches
import pandas as pd

def main():
    print("Exploring StatsBomb Data Structure")
    print("=" * 50)
    
    # Load competitions
    print("\n1. Loading competitions...")
    competitions = load_competitions()
    print(f"Found {len(competitions)} competition/season combinations")
    print("\nSample competitions:")
    print(competitions[['competition_name', 'country_name', 'season_name']].head(10))
    
    # Load a sample of matches
    print("\n2. Loading sample matches...")
    # Try La Liga 2016/2017
    try:
        matches = load_matches(11, 2)  # La Liga, 2016/2017
        print(f"Found {len(matches)} matches in La Liga 2016/2017")
        print("\nSample match:")
        print(matches[['match_id', 'match_date', 'home_team', 'away_team', 'home_score', 'away_score']].head(3))
        
        # Show structure of one match
        if len(matches) > 0:
            match = matches.iloc[0]
            print("\n3. Sample match structure:")
            print(f"Match ID: {match['match_id']}")
            print(f"Date: {match['match_date']}")
            print(f"Home: {match['home_team']}")
            print(f"Away: {match['away_team']}")
    except Exception as e:
        print(f"Error loading matches: {e}")
    
    print("\n" + "=" * 50)
    print("Data exploration complete!")

if __name__ == "__main__":
    main()



