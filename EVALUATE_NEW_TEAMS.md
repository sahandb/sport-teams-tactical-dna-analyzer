# How to Evaluate New Teams Using the Model

## Overview

This guide explains how to use the trained Team DNA Extractor model to evaluate teams that are not in the training dataset.

## Method 1: Using the API Service (Easiest)

If the team's match data is already in StatsBomb and you've added it to your dataset:

### Step 1: Add Team to Dataset

1. Extract features for the new team's matches:
```bash
# Modify build_features.py to include new competitions/matches
# Or manually extract features using the feature engineering functions
```

2. Add the team to the dataset:
```python
# The team will automatically be included when you rebuild features
python build_features.py
python train.py  # Retrain if needed, or just use existing model
```

### Step 2: Use the API

```bash
# Start the service
python predict.py

# Analyze the team
curl -X POST http://localhost:9696/analyze \
  -H "Content-Type: application/json" \
  -d '{"team_name": "New Team Name"}'
```

---

## Method 2: Evaluate Team from Match Data (Programmatic)

If you have match IDs for a new team:

### Step 1: Extract Features

```python
from src.feature_engineering import extract_tactical_features
import pandas as pd
import numpy as np

# Get match IDs for the team you want to evaluate
match_ids = [266989, 266357, 267183]  # Example match IDs
team_id = 217  # Team ID from StatsBomb

# Extract features from all matches
all_features = []
for match_id in match_ids:
    features = extract_tactical_features(match_id, team_id, data_path="../open-data/data")
    if features:
        all_features.append(features)

# Aggregate features (average across matches)
features_df = pd.DataFrame(all_features)
aggregated_features = features_df.mean()
```

### Step 2: Predict Archetype

```python
from src.clustering import load_model, predict_archetype

# Load the trained model
model_dict = load_model('models/archetype_model.pkl')

# Predict archetype
predicted_archetype = predict_archetype(aggregated_features, model_dict)

print(f"Predicted Archetype: {predicted_archetype}")
```

---

## Method 3: Complete Function for New Team Evaluation

Use this complete function:

```python
def evaluate_new_team(match_ids, team_id, data_path="../open-data/data"):
    """
    Evaluate a new team by extracting features from their matches and predicting archetype
    
    Args:
        match_ids: List of match IDs to extract features from
        team_id: Team ID to evaluate
        data_path: Path to StatsBomb data
        
    Returns:
        Dictionary with predicted archetype and team features
    """
    from src.feature_engineering import extract_tactical_features
    from src.clustering import load_model, predict_archetype
    import pandas as pd
    
    # Extract features from all matches
    all_features = []
    for match_id in match_ids:
        features = extract_tactical_features(match_id, team_id, data_path)
        if features:
            all_features.append(features)
    
    if not all_features:
        return None
    
    # Aggregate features (average across matches)
    features_df = pd.DataFrame(all_features)
    aggregated_features = features_df.mean()
    
    # Load model
    model_dict = load_model('models/archetype_model.pkl')
    
    # Predict archetype
    predicted_archetype = predict_archetype(aggregated_features, model_dict)
    
    return {
        'predicted_archetype': predicted_archetype,
        'features': aggregated_features.to_dict(),
        'num_matches': len(all_features)
    }

# Usage
result = evaluate_new_team(
    match_ids=[266989, 266357, 267183], 
    team_id=217, 
    data_path="../open-data/data"
)
print(f"Predicted Archetype: {result['predicted_archetype']}")
print(f"Based on {result['num_matches']} matches")
```

---

## Method 4: Using Raw Features (If You Have Pre-computed Features)

If you already have tactical features computed:

```python
from src.clustering import load_model, predict_archetype
import pandas as pd

# Your team's features (must match the feature columns used in training)
team_features = pd.Series({
    'total_passes': 500,
    'pass_completion_rate': 0.85,
    'avg_pass_length': 20.5,
    'forward_passes_pct': 0.60,
    'pressure_events': 180,
    'counterpress_events': 50,
    'total_shots': 12,
    'shots_on_target': 5,
    'avg_shot_distance': 115.0,
    'total_duels': 30,
    'duels_won': 8,
    'tackles': 20,
    'total_carries': 400,
    'formation': 433
})

# Load model
model_dict = load_model('models/archetype_model.pkl')

# Predict
predicted_archetype = predict_archetype(team_features, model_dict)
print(f"Predicted Archetype: {predicted_archetype}")
```

---

## Understanding the Output

### Archetype Numbers

The model predicts an archetype number (0-6). Each archetype represents a different playing style:

- **Archetype 0-6**: Different tactical styles based on:
  - Passing style (possession vs direct)
  - Pressing intensity (high vs low)
  - Defensive approach (aggressive vs conservative)
  - Attacking style (patient vs direct)

### Getting Archetype Profile

To understand what an archetype means:

```python
from src.recommendations import get_archetype_profile
import pandas as pd

# Load data with archetypes
features_df = pd.read_csv('data/team_features_with_archetypes.csv')

# Get profile for an archetype
profile = get_archetype_profile(5, features_df)  # Archetype 5
print(f"Archetype 5 Profile:")
print(f"  Teams: {profile['team_names']}")
print(f"  Avg Pass Completion: {profile['pass_completion_rate']:.2%}")
print(f"  Avg Pressure Events: {profile['pressure_events']:.0f}")
```

---

## Example: Evaluating a New Team

```python
# Example: Evaluate Manchester City (if you have their match data)

# 1. Get their match IDs from StatsBomb data
match_ids = [12345, 12346, 12347]  # Replace with actual match IDs
team_id = 123  # Replace with actual team ID

# 2. Evaluate
result = evaluate_new_team(match_ids, team_id)

# 3. Get results
print(f"Team Archetype: {result['predicted_archetype']}")
print(f"Features:")
for key, value in result['features'].items():
    print(f"  {key}: {value:.2f}")

# 4. Compare with similar teams
from src.recommendations import get_archetype_profile
profile = get_archetype_profile(result['predicted_archetype'], features_df)
print(f"\nSimilar teams (same archetype): {profile['team_names']}")
```

---

## Important Notes

1. **Feature Consistency**: Make sure to extract features using the same process as training data
2. **Multiple Matches**: Use multiple matches (3+) for more reliable predictions
3. **Data Quality**: Ensure match data is complete and from similar competition level
4. **Model Updates**: If you add many new teams, consider retraining the model

---

## Troubleshooting

### "Team not found" error
- Make sure the team is in your dataset
- Check team name spelling (case-insensitive)
- Verify team_id is correct

### "Feature mismatch" error
- Ensure all required features are present
- Check feature names match training data exactly
- Verify feature values are in expected ranges

### Low confidence predictions
- Use more matches (5+ recommended)
- Ensure matches are from similar competition level
- Check for data quality issues



