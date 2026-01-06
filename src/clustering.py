"""
Clustering module for identifying team tactical archetypes
"""

import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
import pickle
from pathlib import Path


def prepare_features_for_clustering(features_df: pd.DataFrame) -> tuple:
    """
    Prepare features for clustering by scaling and optionally reducing dimensions
    
    Args:
        features_df: DataFrame with tactical features
        
    Returns:
        Tuple of (scaled_features, scaler, pca)
    """
    # Select numeric features (exclude team_id, match_id, etc.)
    feature_cols = [col for col in features_df.columns 
                   if col not in ['team_id', 'team_name', 'match_id', 'competition_id', 'season_id']]
    
    X = features_df[feature_cols].fillna(0)
    
    # Scale features
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Optional: PCA for dimensionality reduction
    pca = None
    # Uncomment if you want to use PCA
    # pca = PCA(n_components=0.95)  # Keep 95% of variance
    # X_scaled = pca.fit_transform(X_scaled)
    
    return X_scaled, scaler, pca, feature_cols


def train_archetype_model(features_df: pd.DataFrame, n_clusters: int = 5, 
                         random_state: int = 42) -> dict:
    """
    Train K-Means clustering model to identify team archetypes
    
    Args:
        features_df: DataFrame with tactical features for teams
        n_clusters: Number of clusters (archetypes) to identify
        random_state: Random state for reproducibility
        
    Returns:
        Dictionary with model, scaler, pca, feature columns, and cluster labels
    """
    # Prepare features
    X_scaled, scaler, pca, feature_cols = prepare_features_for_clustering(features_df)
    
    # Train K-Means
    kmeans = KMeans(n_clusters=n_clusters, random_state=random_state, n_init=10)
    cluster_labels = kmeans.fit_predict(X_scaled)
    
    # Add cluster labels to dataframe
    features_df = features_df.copy()
    features_df['archetype'] = cluster_labels
    
    return {
        'model': kmeans,
        'scaler': scaler,
        'pca': pca,
        'feature_cols': feature_cols,
        'cluster_labels': cluster_labels,
        'features_df': features_df
    }


def predict_archetype(features: pd.Series, model_dict: dict) -> int:
    """
    Predict archetype for a team based on its features
    
    Args:
        features: Series with tactical features
        model_dict: Dictionary with trained model components
        
    Returns:
        Predicted archetype (cluster label)
    """
    model = model_dict['model']
    scaler = model_dict['scaler']
    pca = model_dict['pca']
    feature_cols = model_dict['feature_cols']
    
    # Extract features in correct order
    X = features[feature_cols].fillna(0).values.reshape(1, -1)
    
    # Scale
    X_scaled = scaler.transform(X)
    
    # Apply PCA if used
    if pca is not None:
        X_scaled = pca.transform(X_scaled)
    
    # Predict
    archetype = model.predict(X_scaled)[0]
    
    return archetype


def save_model(model_dict: dict, filepath: str):
    """Save trained model to file"""
    with open(filepath, 'wb') as f:
        pickle.dump(model_dict, f)


def load_model(filepath: str) -> dict:
    """Load trained model from file"""
    with open(filepath, 'rb') as f:
        return pickle.load(f)



