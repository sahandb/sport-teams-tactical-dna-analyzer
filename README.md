# Team DNA Extractor

A machine learning project that identifies team tactical archetypes from football match data and provides tactical recommendations for upcoming matches.

## Problem Description

Football teams have distinct playing styles (tactical DNA) that can be identified through their match event data. This project:

1. **Extracts Team Tactical DNA**: Clusters teams into tactical archetypes based on their playing patterns (passing style, pressing intensity, formation preferences, etc.)

2. **Provides Tactical Recommendations**: Given an opponent's tactical archetype, recommends optimal tactical adjustments for match preparation

## Dataset

This project uses [StatsBomb Open Data](https://github.com/statsbomb/open-data), which provides:
- Match event data (passes, shots, pressure, duels, etc.)
- Team formations and lineups
- Match metadata (competitions, seasons, results)

## Project Structure

```
team-dna-extractor/
├── README.md
├── requirements.txt
├── notebook.ipynb          # EDA and model development
├── train.py                # Training script
├── predict.py              # Prediction/recommendation service
├── Dockerfile
├── data/                   # StatsBomb data (or download instructions)
├── models/                 # Saved models
├── src/                    # Source code modules
└── tests/                  # Unit tests
```

## How to Run

### Setup

1. Activate the mamba environment:
```bash
mamba activate team-dna-extractor
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. The StatsBomb data should be in `../open-data/data/` (relative to project root)

### Building the Dataset

First, extract features from StatsBomb data:
```bash
python build_features.py
```

This will create:
- `data/team_features_per_match.csv` - Features for each team in each match
- `data/team_features_aggregated.csv` - Aggregated features per team

### Training

Train the clustering model:
```bash
python train.py
```

This will:
- Load the aggregated features
- Train K-Means clustering model to identify team archetypes
- Save the model to `models/archetype_model.pkl`
- Save features with archetypes to `data/team_features_with_archetypes.csv`

### Running the Service

Start the Flask API service:
```bash
python predict.py
```

The service will run on `http://0.0.0.0:9696`

### API Endpoints

- `GET /health` - Health check
- `GET /teams` - List all available teams
- `POST /analyze` - Analyze a team's tactical DNA
  ```json
  {"team_name": "Barcelona"}
  ```
- `POST /recommend` - Get tactical recommendations
  ```json
  {"team_name": "Barcelona", "opponent_name": "Real Madrid"}
  ```

### Docker Deployment

Build the Docker image:
```bash
docker build -t team-dna-extractor .
```

Run the container:
```bash
docker run -p 9696:9696 team-dna-extractor
```

## Model Output

- **Team Archetype**: Identifies team's tactical style (e.g., "High-Pressing Possession", "Counter-Attacking")
- **Tactical Recommendations**: Suggests optimal tactics based on opponent analysis
- **Match Outcome Prediction**: Predicts match result with recommended tactics

## Evaluating New Teams

To evaluate teams not in the training dataset, see [EVALUATE_NEW_TEAMS.md](EVALUATE_NEW_TEAMS.md) for detailed instructions.

Quick example:
```python
from src.clustering import load_model, predict_archetype
from src.feature_engineering import extract_tactical_features
import pandas as pd

# Extract features from match data
match_ids = [266989, 266357]
team_id = 217
features = [extract_tactical_features(mid, team_id) for mid in match_ids]
aggregated = pd.DataFrame(features).mean()

# Predict archetype
model = load_model('models/archetype_model.pkl')
archetype = predict_archetype(aggregated, model)
print(f"Predicted Archetype: {archetype}")
```

## Deployment

### Local Deployment with Docker

```bash
# Build image
docker build -t team-dna-extractor .

# Run container
docker run -p 9696:9696 team-dna-extractor
```

### Cloud Deployment

The service can be deployed to:
- **AWS**: Use ECS, EC2, or Lambda
- **Google Cloud**: Use Cloud Run or App Engine
- **Heroku**: Use Procfile and deploy
- **Railway/Render**: Direct deployment from GitHub

See `DEPLOYMENT.md` for detailed cloud deployment instructions.

## License

This project uses StatsBomb Open Data. Please credit StatsBomb when publishing results.

