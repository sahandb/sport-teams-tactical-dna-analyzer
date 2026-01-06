# How to Use Team DNA Extractor

## 🚀 Quick Start

### Step 1: Start the Service

Open a terminal and run:

```bash
cd team-dna-extractor
mamba activate team-dna-extractor
python predict.py
```

You should see:
```
Models and data loaded successfully!
Starting Team DNA Extractor service...
Endpoints:
  GET  /health - Health check
  GET  /teams - List all teams
  POST /analyze - Analyze team tactical DNA
  POST /recommend - Get tactical recommendations
 * Running on http://0.0.0.0:9696
```

**Keep this terminal open!** The service is now running.

---

### Step 2: Use the Service

You have 3 options:

#### Option A: Run the Example Script (Easiest)

Open **another terminal** and run:

```bash
cd team-dna-extractor
mamba activate team-dna-extractor
python example_usage.py
```

This will show you:
- List of all teams
- Team analysis example
- Tactical recommendations example
- Team comparison example

#### Option B: Use Python Requests

```python
import requests

# Analyze a team
response = requests.post(
    "http://localhost:9696/analyze",
    json={"team_name": "Barcelona"}
)
print(response.json())

# Get recommendations
response = requests.post(
    "http://localhost:9696/recommend",
    json={
        "team_name": "Barcelona",
        "opponent_name": "Real Madrid"
    }
)
print(response.json())
```

#### Option C: Use curl (Command Line)

```bash
# List all teams
curl http://localhost:9696/teams

# Analyze a team
curl -X POST http://localhost:9696/analyze \
  -H "Content-Type: application/json" \
  -d '{"team_name": "Barcelona"}'

# Get recommendations
curl -X POST http://localhost:9696/recommend \
  -H "Content-Type: application/json" \
  -d '{"team_name": "Barcelona", "opponent_name": "Real Madrid"}'
```

---

## 📋 API Endpoints

### 1. Health Check
```bash
GET /health
```
Returns service status.

**Response:**
```json
{
  "status": "healthy",
  "model_loaded": true,
  "data_loaded": true
}
```

---

### 2. List Teams
```bash
GET /teams
```
Returns all available teams with their IDs and archetypes.

**Response:**
```json
{
  "teams": [
    {
      "team_id": 217,
      "team_name": "Barcelona",
      "archetype": 5
    },
    ...
  ]
}
```

---

### 3. Analyze Team
```bash
POST /analyze
Content-Type: application/json

{
  "team_name": "Barcelona"
}
```
or
```json
{
  "team_id": 217
}
```

**Response:**
```json
{
  "team_id": 217,
  "team_name": "Barcelona",
  "archetype": 5,
  "tactical_profile": {
    "pass_completion_rate": 0.855,
    "avg_pass_length": 20.3,
    "pressure_events": 196.0,
    "total_shots": 14.0,
    "formation": 433
  },
  "num_matches": 3
}
```

---

### 4. Get Recommendations
```bash
POST /recommend
Content-Type: application/json

{
  "team_name": "Barcelona",
  "opponent_name": "Real Madrid"
}
```

**Response:**
```json
{
  "your_team": {
    "team_id": 217,
    "team_name": "Barcelona",
    "archetype": 5
  },
  "opponent": {
    "team_id": 220,
    "team_name": "Real Madrid",
    "archetype": 2
  },
  "recommendations": {
    "your_archetype": 5,
    "opponent_archetype": 2,
    "opponent_strengths": [
      "High shot volume - attacking threat"
    ],
    "opponent_weaknesses": [
      "Lower pressing intensity - may allow more time on ball"
    ],
    "tactical_suggestions": [
      "Opponent presses less - you may have more time on the ball to build attacks",
      "Opponent creates many shots - focus on defensive organization and limiting space"
    ]
  }
}
```

---

## 💡 Usage Examples

### Example 1: Find Your Team's Archetype

```python
import requests

response = requests.post(
    "http://localhost:9696/analyze",
    json={"team_name": "Barcelona"}
)
data = response.json()
print(f"{data['team_name']} is Archetype {data['archetype']}")
```

### Example 2: Get Match Preparation Tips

```python
import requests

response = requests.post(
    "http://localhost:9696/recommend",
    json={
        "team_name": "Barcelona",
        "opponent_name": "Real Madrid"
    }
)
recs = response.json()['recommendations']

print("Tactical Recommendations:")
for suggestion in recs['tactical_suggestions']:
    print(f"  • {suggestion}")
```

### Example 3: Compare Multiple Teams

```python
import requests

teams = ["Barcelona", "Real Madrid", "Atlético Madrid"]
for team in teams:
    response = requests.post(
        "http://localhost:9696/analyze",
        json={"team_name": team}
    )
    data = response.json()
    print(f"{team}: Archetype {data['archetype']}")
```

---

## 🐳 Using Docker

### Build the image:
```bash
docker build -t team-dna-extractor .
```

### Run the container:
```bash
docker run -p 9696:9696 team-dna-extractor
```

Then use the same API endpoints at `http://localhost:9696`

---

## 📊 Understanding the Output

### Archetypes
Teams are clustered into 7 archetypes based on their playing style:
- **Archetype 0-6**: Different tactical styles (e.g., high-pressing, possession-based, counter-attacking)

### Tactical Profile
- **pass_completion_rate**: Percentage of successful passes
- **avg_pass_length**: Average distance of passes (meters)
- **pressure_events**: Number of pressing actions per match
- **total_shots**: Shots attempted per match
- **formation**: Preferred formation (e.g., 433, 4141)

### Recommendations
The system analyzes opponent strengths/weaknesses and suggests:
- Pressing strategies
- Defensive adjustments
- Attacking opportunities
- Formation considerations

---

## 🔧 Troubleshooting

### Service won't start
- Make sure you're in the `team-dna-extractor` directory
- Check that the model file exists: `models/archetype_model.pkl`
- Check that data files exist: `data/team_features_with_archetypes.csv`

### "Connection refused" error
- Make sure the service is running (`python predict.py`)
- Check the port 9696 is not in use
- Try `http://127.0.0.1:9696` instead of `localhost`

### Team not found
- Check available teams: `GET /teams`
- Use exact team name or team_id
- Team names are case-insensitive but must match

---

## 📝 Next Steps

1. **Run the notebook**: Open `notebook.ipynb` for visualizations
2. **Add more data**: Modify `build_features.py` to include more competitions
3. **Enhance recommendations**: Improve logic in `src/recommendations.py`
4. **Deploy**: Use Dockerfile to deploy to cloud



