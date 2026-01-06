"""
Test feature extraction on a sample match
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent))

from src.data_processing import load_matches, load_events
from src.feature_engineering import extract_tactical_features
import json

def main():
    print("Testing Feature Extraction")
    print("=" * 50)
    
    # Load a sample match
    matches = load_matches(11, 2)  # La Liga 2016/2017
    match = matches.iloc[0]
    match_id = match['match_id']
    
    print(f"\nTesting with Match ID: {match_id}")
    print(f"Home: {match['home_team']['home_team_name']} (ID: {match['home_team']['home_team_id']})")
    print(f"Away: {match['away_team']['away_team_name']} (ID: {match['away_team']['away_team_id']})")
    
    # Extract features for home team
    home_team_id = match['home_team']['home_team_id']
    print(f"\nExtracting features for {match['home_team']['home_team_name']}...")
    home_features = extract_tactical_features(match_id, home_team_id)
    
    if home_features:
        print("\nHome Team Features:")
        for key, value in home_features.items():
            print(f"  {key}: {value}")
    else:
        print("No features extracted for home team")
    
    # Extract features for away team
    away_team_id = match['away_team']['away_team_id']
    print(f"\nExtracting features for {match['away_team']['away_team_name']}...")
    away_features = extract_tactical_features(match_id, away_team_id)
    
    if away_features:
        print("\nAway Team Features:")
        for key, value in away_features.items():
            print(f"  {key}: {value}")
    else:
        print("No features extracted for away team")
    
    print("\n" + "=" * 50)

if __name__ == "__main__":
    main()



