"""
Script to build tactical features dataset for all teams
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np
import json
from tqdm import tqdm

sys.path.append(str(Path(__file__).parent))

from src.data_processing import load_competitions, load_matches
from src.feature_engineering import extract_tactical_features


def build_team_features_dataset(competitions_to_use: list = None, 
                                data_path: str = "../open-data/data",
                                max_matches_per_team: int = 50) -> pd.DataFrame:
    """
    Build a dataset of tactical features for all teams
    
    Args:
        competitions_to_use: List of (competition_id, season_id) tuples to use
        data_path: Path to StatsBomb data
        max_matches_per_team: Maximum matches to process per team
        
    Returns:
        DataFrame with team features
    """
    all_features = []
    
    # Load competitions
    competitions_df = load_competitions(data_path)
    
    # If no specific competitions provided, use a subset (e.g., recent La Liga seasons)
    if competitions_to_use is None:
        # Use La Liga 2016-2020 for now (good data coverage)
        competitions_to_use = [
            (11, 2),   # La Liga 2016/2017
            (11, 4),   # La Liga 2018/2019
            (11, 42),  # La Liga 2019/2020
        ]
    
    print(f"Processing {len(competitions_to_use)} competition/season combinations...")
    
    for comp_id, season_id in competitions_to_use:
        print(f"\nProcessing Competition {comp_id}, Season {season_id}...")
        
        try:
            matches = load_matches(comp_id, season_id, data_path)
            print(f"  Found {len(matches)} matches")
            
            # Process each match
            for idx, match in tqdm(matches.iterrows(), total=len(matches), desc=f"  Processing matches"):
                match_id = match['match_id']
                
                # Extract features for home team
                home_team_id = match['home_team']['home_team_id']
                home_team_name = match['home_team']['home_team_name']
                home_features = extract_tactical_features(match_id, home_team_id, data_path)
                
                if home_features:
                    home_features['team_id'] = home_team_id
                    home_features['team_name'] = home_team_name
                    home_features['match_id'] = match_id
                    home_features['competition_id'] = comp_id
                    home_features['season_id'] = season_id
                    home_features['home'] = True
                    all_features.append(home_features)
                
                # Extract features for away team
                away_team_id = match['away_team']['away_team_id']
                away_team_name = match['away_team']['away_team_name']
                away_features = extract_tactical_features(match_id, away_team_id, data_path)
                
                if away_features:
                    away_features['team_id'] = away_team_id
                    away_features['team_name'] = away_team_name
                    away_features['match_id'] = match_id
                    away_features['competition_id'] = comp_id
                    away_features['season_id'] = season_id
                    away_features['home'] = False
                    all_features.append(away_features)
        
        except Exception as e:
            print(f"  Error processing {comp_id}/{season_id}: {e}")
            continue
    
    if all_features:
        features_df = pd.DataFrame(all_features)
        print(f"\nBuilt dataset with {len(features_df)} team-match observations")
        return features_df
    else:
        return pd.DataFrame()


def aggregate_team_features(features_df: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregate features per team (average across matches)
    
    Args:
        features_df: DataFrame with per-match features
        
    Returns:
        DataFrame with aggregated team features
    """
    # Group by team and aggregate
    numeric_cols = features_df.select_dtypes(include=[np.number]).columns
    numeric_cols = [col for col in numeric_cols if col not in ['team_id', 'match_id', 'competition_id', 'season_id', 'home']]
    
    aggregated = features_df.groupby(['team_id', 'team_name'])[numeric_cols].mean().reset_index()
    aggregated['num_matches'] = features_df.groupby(['team_id', 'team_name']).size().values
    
    return aggregated


def main():
    print("Building Team Features Dataset")
    print("=" * 50)
    
    # Build features
    features_df = build_team_features_dataset()
    
    if not features_df.empty:
        # Save per-match features
        output_file = Path("data/team_features_per_match.csv")
        output_file.parent.mkdir(exist_ok=True)
        features_df.to_csv(output_file, index=False)
        print(f"\nSaved per-match features to {output_file}")
        
        # Aggregate by team
        aggregated_df = aggregate_team_features(features_df)
        
        # Save aggregated features
        output_file_agg = Path("data/team_features_aggregated.csv")
        aggregated_df.to_csv(output_file_agg, index=False)
        print(f"Saved aggregated team features to {output_file_agg}")
        print(f"\nDataset contains {len(aggregated_df)} unique teams")
        print("\nSample aggregated features:")
        print(aggregated_df.head())
    else:
        print("No features extracted!")


if __name__ == "__main__":
    main()

