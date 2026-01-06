"""
Feature engineering module for extracting tactical metrics from match events
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from src.data_processing import load_events


def extract_tactical_features(match_id: int, team_id: int, data_path: str = "../open-data/data") -> Dict:
    """
    Extract tactical features for a team in a specific match
    
    Args:
        match_id: Match ID
        team_id: Team ID
        data_path: Path to StatsBomb data directory
        
    Returns:
        Dictionary with tactical features
    """
    events = load_events(match_id, data_path)
    
    # Filter events for this team
    team_events = [e for e in events if e.get('team', {}).get('id') == team_id]
    
    if not team_events:
        return None
    
    features = {}
    
    # Pass metrics
    passes = [e for e in team_events if e.get('type', {}).get('name') == 'Pass']
    if passes:
        features['total_passes'] = len(passes)
        features['pass_completion_rate'] = sum(1 for p in passes if p.get('pass', {}).get('outcome') is None) / len(passes)
        features['avg_pass_length'] = np.mean([p.get('pass', {}).get('length', 0) for p in passes if p.get('pass', {}).get('length')])
        features['forward_passes_pct'] = sum(1 for p in passes if p.get('pass', {}).get('end_location') and 
                                            p.get('location') and 
                                            p.get('pass', {}).get('end_location')[0] > p.get('location')[0]) / len(passes)
    else:
        features['total_passes'] = 0
        features['pass_completion_rate'] = 0
        features['avg_pass_length'] = 0
        features['forward_passes_pct'] = 0
    
    # Pressing metrics
    pressure_events = [e for e in team_events if e.get('type', {}).get('name') == 'Pressure']
    features['pressure_events'] = len(pressure_events)
    features['counterpress_events'] = sum(1 for e in team_events if e.get('counterpress', False))
    
    # Shot metrics
    shots = [e for e in team_events if e.get('type', {}).get('name') == 'Shot']
    features['total_shots'] = len(shots)
    features['shots_on_target'] = sum(1 for s in shots if s.get('shot', {}).get('outcome', {}).get('name') in ['Goal', 'Saved', 'Saved To Post'])
    features['avg_shot_distance'] = np.mean([s.get('shot', {}).get('end_location', [0, 0])[0] for s in shots if s.get('shot', {}).get('end_location')]) if shots else 0
    
    # Defensive metrics
    duels = [e for e in team_events if e.get('type', {}).get('name') == 'Duel']
    features['total_duels'] = len(duels)
    features['duels_won'] = sum(1 for d in duels if d.get('duel', {}).get('outcome', {}).get('name') == 'Won')
    features['tackles'] = sum(1 for d in duels if d.get('duel', {}).get('type', {}).get('name') == 'Tackle')
    
    # Possession and ball progression
    carries = [e for e in team_events if e.get('type', {}).get('name') == 'Carry']
    features['total_carries'] = len(carries)
    
    # Formation (from Starting XI event)
    starting_xi = [e for e in events if e.get('type', {}).get('name') == 'Starting XI' and 
                   e.get('team', {}).get('id') == team_id]
    if starting_xi:
        features['formation'] = starting_xi[0].get('tactics', {}).get('formation', 0)
    else:
        features['formation'] = 0
    
    return features


def extract_team_season_features(team_id: int, competition_id: int, season_id: int, 
                                 matches_df: pd.DataFrame, data_path: str = "../open-data/data") -> Dict:
    """
    Extract aggregated tactical features for a team across a season
    
    Args:
        team_id: Team ID
        competition_id: Competition ID
        season_id: Season ID
        matches_df: DataFrame with matches
        data_path: Path to StatsBomb data directory
        
    Returns:
        Dictionary with aggregated tactical features
    """
    # Get matches for this team in this season
    team_matches = matches_df[
        ((matches_df['home_team'].apply(lambda x: x.get('home_team_id') if isinstance(x, dict) else None) == team_id) |
         (matches_df['away_team'].apply(lambda x: x.get('away_team_id') if isinstance(x, dict) else None) == team_id)) &
        (matches_df['competition'].apply(lambda x: x.get('competition_id') if isinstance(x, dict) else None) == competition_id) &
        (matches_df['season'].apply(lambda x: x.get('season_id') if isinstance(x, dict) else None) == season_id)
    ]
    
    if team_matches.empty:
        return None
    
    all_features = []
    
    for _, match in team_matches.iterrows():
        match_id = match['match_id']
        features = extract_tactical_features(match_id, team_id, data_path)
        if features:
            all_features.append(features)
    
    if not all_features:
        return None
    
    # Aggregate features across matches
    features_df = pd.DataFrame(all_features)
    aggregated = features_df.mean().to_dict()
    aggregated['num_matches'] = len(all_features)
    
    return aggregated



