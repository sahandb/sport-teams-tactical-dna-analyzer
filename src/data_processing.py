"""
Data processing module for loading and parsing StatsBomb data
"""

import json
import pandas as pd
from pathlib import Path
from typing import List, Dict, Optional


def load_competitions(data_path: str = "../open-data/data") -> pd.DataFrame:
    """
    Load competitions data
    
    Args:
        data_path: Path to StatsBomb data directory
        
    Returns:
        DataFrame with competitions information
    """
    competitions_file = Path(data_path) / "competitions.json"
    with open(competitions_file, 'r') as f:
        competitions = json.load(f)
    return pd.DataFrame(competitions)


def load_matches(competition_id: int, season_id: int, data_path: str = "../open-data/data") -> pd.DataFrame:
    """
    Load matches for a specific competition and season
    
    Args:
        competition_id: Competition ID
        season_id: Season ID
        data_path: Path to StatsBomb data directory
        
    Returns:
        DataFrame with matches information
    """
    matches_file = Path(data_path) / "matches" / str(competition_id) / f"{season_id}.json"
    with open(matches_file, 'r') as f:
        matches = json.load(f)
    return pd.DataFrame(matches)


def load_events(match_id: int, data_path: str = "../open-data/data") -> List[Dict]:
    """
    Load events for a specific match
    
    Args:
        match_id: Match ID
        data_path: Path to StatsBomb data directory
        
    Returns:
        List of event dictionaries
    """
    events_file = Path(data_path) / "events" / f"{match_id}.json"
    with open(events_file, 'r') as f:
        events = json.load(f)
    return events


def load_lineups(match_id: int, data_path: str = "../open-data/data") -> List[Dict]:
    """
    Load lineups for a specific match
    
    Args:
        match_id: Match ID
        data_path: Path to StatsBomb data directory
        
    Returns:
        List of lineup dictionaries
    """
    lineups_file = Path(data_path) / "lineups" / f"{match_id}.json"
    with open(lineups_file, 'r') as f:
        lineups = json.load(f)
    return lineups


def get_all_matches(data_path: str = "../open-data/data") -> pd.DataFrame:
    """
    Load all available matches from StatsBomb data
    
    Args:
        data_path: Path to StatsBomb data directory
        
    Returns:
        DataFrame with all matches
    """
    all_matches = []
    matches_dir = Path(data_path) / "matches"
    
    for comp_dir in matches_dir.iterdir():
        if comp_dir.is_dir():
            competition_id = int(comp_dir.name)
            for season_file in comp_dir.glob("*.json"):
                season_id = int(season_file.stem)
                try:
                    matches = load_matches(competition_id, season_id, data_path)
                    all_matches.append(matches)
                except Exception as e:
                    print(f"Error loading {competition_id}/{season_id}: {e}")
                    continue
    
    if all_matches:
        return pd.concat(all_matches, ignore_index=True)
    return pd.DataFrame()



