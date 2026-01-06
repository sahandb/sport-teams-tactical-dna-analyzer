"""
Recommendation system for tactical suggestions based on team archetypes
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional


def get_archetype_profile(archetype: int, features_df: pd.DataFrame) -> Dict:
    """
    Get average tactical profile for an archetype
    
    Args:
        archetype: Archetype cluster label
        features_df: DataFrame with team features and archetypes
        
    Returns:
        Dictionary with average tactical metrics for the archetype
    """
    archetype_teams = features_df[features_df['archetype'] == archetype]
    
    if archetype_teams.empty:
        return None
    
    # Calculate average metrics
    numeric_cols = archetype_teams.select_dtypes(include=[np.number]).columns
    numeric_cols = [col for col in numeric_cols if col not in ['team_id', 'archetype', 'num_matches']]
    
    profile = archetype_teams[numeric_cols].mean().to_dict()
    profile['num_teams'] = len(archetype_teams)
    profile['team_names'] = archetype_teams['team_name'].tolist()
    
    return profile


def analyze_opponent_strengths_weaknesses(opponent_archetype: int, 
                                         features_df: pd.DataFrame) -> Dict:
    """
    Analyze strengths and weaknesses of an opponent based on their archetype
    
    Args:
        opponent_archetype: Opponent's archetype
        features_df: DataFrame with team features
        
    Returns:
        Dictionary with strengths and weaknesses
    """
    profile = get_archetype_profile(opponent_archetype, features_df)
    
    if profile is None:
        return None
    
    # Define thresholds for strengths/weaknesses
    all_teams_avg = features_df.select_dtypes(include=[np.number]).mean()
    
    strengths = []
    weaknesses = []
    
    # Analyze key metrics
    if profile.get('pass_completion_rate', 0) > all_teams_avg.get('pass_completion_rate', 0) * 1.05:
        strengths.append("High pass completion rate - good ball retention")
    elif profile.get('pass_completion_rate', 0) < all_teams_avg.get('pass_completion_rate', 0) * 0.95:
        weaknesses.append("Lower pass completion rate - may lose possession frequently")
    
    if profile.get('pressure_events', 0) > all_teams_avg.get('pressure_events', 0) * 1.1:
        strengths.append("High pressing intensity - aggressive defensive approach")
    elif profile.get('pressure_events', 0) < all_teams_avg.get('pressure_events', 0) * 0.9:
        weaknesses.append("Lower pressing intensity - may allow more time on ball")
    
    if profile.get('total_shots', 0) > all_teams_avg.get('total_shots', 0) * 1.1:
        strengths.append("High shot volume - attacking threat")
    elif profile.get('total_shots', 0) < all_teams_avg.get('total_shots', 0) * 0.9:
        weaknesses.append("Lower shot volume - less attacking threat")
    
    if profile.get('tackles', 0) > all_teams_avg.get('tackles', 0) * 1.1:
        strengths.append("High tackle count - strong defensive actions")
    elif profile.get('tackles', 0) < all_teams_avg.get('tackles', 0) * 0.9:
        weaknesses.append("Fewer tackles - may be vulnerable defensively")
    
    return {
        'strengths': strengths,
        'weaknesses': weaknesses,
        'profile': profile
    }


def generate_tactical_recommendations(your_archetype: int, 
                                     opponent_archetype: int,
                                     features_df: pd.DataFrame) -> Dict:
    """
    Generate tactical recommendations based on archetype matchup
    
    Args:
        your_archetype: Your team's archetype
        opponent_archetype: Opponent's archetype
        features_df: DataFrame with team features
        
    Returns:
        Dictionary with tactical recommendations
    """
    your_profile = get_archetype_profile(your_archetype, features_df)
    opponent_analysis = analyze_opponent_strengths_weaknesses(opponent_archetype, features_df)
    
    if your_profile is None or opponent_analysis is None:
        return None
    
    recommendations = {
        'your_archetype': your_archetype,
        'opponent_archetype': opponent_archetype,
        'opponent_strengths': opponent_analysis['strengths'],
        'opponent_weaknesses': opponent_analysis['weaknesses'],
        'tactical_suggestions': []
    }
    
    # Generate recommendations based on opponent weaknesses
    opponent_profile = opponent_analysis['profile']
    all_teams_avg = features_df.select_dtypes(include=[np.number]).mean()
    
    # Pressing recommendations
    if opponent_profile.get('pass_completion_rate', 0) < all_teams_avg.get('pass_completion_rate', 0):
        recommendations['tactical_suggestions'].append(
            "Apply high pressing - opponent has lower pass completion, may force turnovers"
        )
    
    if opponent_profile.get('pressure_events', 0) < all_teams_avg.get('pressure_events', 0):
        recommendations['tactical_suggestions'].append(
            "Opponent presses less - you may have more time on the ball to build attacks"
        )
    
    # Defensive recommendations
    if opponent_profile.get('total_shots', 0) > all_teams_avg.get('total_shots', 0):
        recommendations['tactical_suggestions'].append(
            "Opponent creates many shots - focus on defensive organization and limiting space"
        )
    
    # Attacking recommendations
    if opponent_profile.get('tackles', 0) < all_teams_avg.get('tackles', 0):
        recommendations['tactical_suggestions'].append(
            "Opponent tackles less - may be vulnerable to dribbles and direct attacks"
        )
    
    if opponent_profile.get('total_duels', 0) < all_teams_avg.get('total_duels', 0):
        recommendations['tactical_suggestions'].append(
            "Opponent engages in fewer duels - may struggle with physical battles"
        )
    
    # Formation recommendations (simplified)
    if opponent_profile.get('formation', 0) > 4000:  # Likely 4-3-3 or similar
        recommendations['tactical_suggestions'].append(
            "Opponent likely uses wide formation - consider compact defensive shape"
        )
    
    return recommendations



