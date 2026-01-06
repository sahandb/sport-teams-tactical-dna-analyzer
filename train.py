"""
Training script for Team DNA Extractor
Trains the clustering model to identify team tactical archetypes
"""

import pickle
import pandas as pd
import numpy as np
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent))

from src.clustering import train_archetype_model, save_model

def main():
    """
    Main training function
    """
    print("Team DNA Extractor - Training")
    print("=" * 50)
    
    # Load aggregated team features
    features_file = Path("data/team_features_aggregated.csv")
    if not features_file.exists():
        print(f"Error: Features file not found at {features_file}")
        print("Please run build_features.py first to create the dataset.")
        return
    
    print(f"\nLoading features from {features_file}...")
    features_df = pd.read_csv(features_file)
    print(f"Loaded {len(features_df)} teams")
    
    # Train clustering model
    print("\nTraining clustering model...")
    print("Trying different numbers of clusters...")
    
    best_model = None
    best_n_clusters = 5  # Default
    
    # Try different numbers of clusters and evaluate (simple approach)
    for n_clusters in [3, 4, 5, 6, 7]:
        print(f"\n  Testing {n_clusters} clusters...")
        model_dict = train_archetype_model(features_df, n_clusters=n_clusters, random_state=42)
        
        # Calculate within-cluster sum of squares (inertia)
        inertia = model_dict['model'].inertia_
        print(f"    Inertia: {inertia:.2f}")
        
        if best_model is None or inertia < best_model['model'].inertia_:
            best_model = model_dict
            best_n_clusters = n_clusters
    
    print(f"\nBest model uses {best_n_clusters} clusters")
    
    # Analyze clusters
    print("\nCluster distribution:")
    cluster_counts = pd.Series(best_model['cluster_labels']).value_counts().sort_index()
    for cluster, count in cluster_counts.items():
        print(f"  Archetype {cluster}: {count} teams")
    
    # Show sample teams in each cluster
    features_df_with_clusters = best_model['features_df']
    print("\nSample teams per archetype:")
    for cluster in sorted(features_df_with_clusters['archetype'].unique()):
        cluster_teams = features_df_with_clusters[features_df_with_clusters['archetype'] == cluster]
        print(f"\n  Archetype {cluster}:")
        for _, team in cluster_teams.head(3).iterrows():
            print(f"    - {team['team_name']}")
    
    # Save model
    models_dir = Path("models")
    models_dir.mkdir(exist_ok=True)
    model_file = models_dir / "archetype_model.pkl"
    
    print(f"\nSaving model to {model_file}...")
    save_model(best_model, model_file)
    print("Model saved successfully!")
    
    # Save features with clusters
    output_file = Path("data/team_features_with_archetypes.csv")
    features_df_with_clusters.to_csv(output_file, index=False)
    print(f"Features with archetypes saved to {output_file}")

if __name__ == "__main__":
    main()

