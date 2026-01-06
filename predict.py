"""
Prediction/Recommendation service for Team DNA Extractor
Provides team analysis and tactical recommendations via web API
"""

from flask import Flask, jsonify, request
import pickle
import pandas as pd
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent))

from src.clustering import load_model, predict_archetype
from src.recommendations import get_archetype_profile, generate_tactical_recommendations

app = Flask(__name__)

# Load models and data
models_dir = Path("models")
data_dir = Path("data")

try:
    model_dict = load_model(models_dir / "archetype_model.pkl")
    features_df = pd.read_csv(data_dir / "team_features_with_archetypes.csv")
    print("Models and data loaded successfully!")
except Exception as e:
    print(f"Error loading models: {e}")
    print("Please run train.py first to train the model.")
    model_dict = None
    features_df = None


@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "model_loaded": model_dict is not None,
        "data_loaded": features_df is not None
    })


@app.route("/analyze", methods=["POST"])
def analyze_team():
    """
    Analyze a team's tactical DNA
    Expected input: {"team_id": 123} or {"team_name": "Barcelona"}
    """
    if model_dict is None or features_df is None:
        return jsonify({"error": "Model not loaded. Please train the model first."}), 500
    
    data = request.get_json()
    
    # Find team
    if 'team_id' in data:
        team = features_df[features_df['team_id'] == data['team_id']]
    elif 'team_name' in data:
        team = features_df[features_df['team_name'].str.contains(data['team_name'], case=False, na=False)]
    else:
        return jsonify({"error": "Please provide 'team_id' or 'team_name'"}), 400
    
    if team.empty:
        return jsonify({"error": "Team not found"}), 404
    
    team = team.iloc[0]
    archetype = int(team['archetype'])
    profile = get_archetype_profile(archetype, features_df)
    
    return jsonify({
        "team_id": int(team['team_id']),
        "team_name": team['team_name'],
        "archetype": archetype,
        "tactical_profile": {
            "pass_completion_rate": float(team['pass_completion_rate']),
            "avg_pass_length": float(team['avg_pass_length']),
            "pressure_events": float(team['pressure_events']),
            "total_shots": float(team['total_shots']),
            "formation": int(team['formation']),
        },
        "archetype_profile": profile,
        "num_matches": int(team['num_matches'])
    })


@app.route("/recommend", methods=["POST"])
def recommend_tactics():
    """
    Get tactical recommendations for a match
    Expected input: {"team_id": 123, "opponent_id": 456} or {"team_name": "Barcelona", "opponent_name": "Real Madrid"}
    """
    if model_dict is None or features_df is None:
        return jsonify({"error": "Model not loaded. Please train the model first."}), 500
    
    data = request.get_json()
    
    # Find your team
    if 'team_id' in data:
        your_team = features_df[features_df['team_id'] == data['team_id']]
    elif 'team_name' in data:
        your_team = features_df[features_df['team_name'].str.contains(data['team_name'], case=False, na=False)]
    else:
        return jsonify({"error": "Please provide 'team_id' or 'team_name' for your team"}), 400
    
    if your_team.empty:
        return jsonify({"error": "Your team not found"}), 404
    
    # Find opponent
    if 'opponent_id' in data:
        opponent = features_df[features_df['team_id'] == data['opponent_id']]
    elif 'opponent_name' in data:
        opponent = features_df[features_df['team_name'].str.contains(data['opponent_name'], case=False, na=False)]
    else:
        return jsonify({"error": "Please provide 'opponent_id' or 'opponent_name'"}), 400
    
    if opponent.empty:
        return jsonify({"error": "Opponent not found"}), 404
    
    your_team = your_team.iloc[0]
    opponent = opponent.iloc[0]
    
    your_archetype = int(your_team['archetype'])
    opponent_archetype = int(opponent['archetype'])
    
    recommendations = generate_tactical_recommendations(
        your_archetype, 
        opponent_archetype, 
        features_df
    )
    
    return jsonify({
        "your_team": {
            "team_id": int(your_team['team_id']),
            "team_name": your_team['team_name'],
            "archetype": your_archetype
        },
        "opponent": {
            "team_id": int(opponent['team_id']),
            "team_name": opponent['team_name'],
            "archetype": opponent_archetype
        },
        "recommendations": recommendations
    })


@app.route("/teams", methods=["GET"])
def list_teams():
    """List all available teams"""
    if features_df is None:
        return jsonify({"error": "Data not loaded"}), 500
    
    teams = features_df[['team_id', 'team_name', 'archetype']].to_dict('records')
    return jsonify({"teams": teams})


if __name__ == "__main__":
    print("Starting Team DNA Extractor service...")
    print("Endpoints:")
    print("  GET  /health - Health check")
    print("  GET  /teams - List all teams")
    print("  POST /analyze - Analyze team tactical DNA")
    print("  POST /recommend - Get tactical recommendations")
    app.run(host="0.0.0.0", port=9696, debug=True)

