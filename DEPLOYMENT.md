# Deployment Documentation

## Local Deployment

The service can be deployed locally using Docker or directly with Python.

### Option 1: Docker Deployment

```bash
# Build the image
docker build -t team-dna-extractor .

# Run the container
docker run -p 9696:9696 team-dna-extractor
```

### Option 2: Direct Python Deployment

```bash
# Activate environment
mamba activate team-dna-extractor

# Start the service
python predict.py
```

## Service Status

The service runs on `http://localhost:9696` and provides the following endpoints:

- `GET /health` - Health check
- `GET /teams` - List all teams
- `POST /analyze` - Analyze team tactical DNA
- `POST /recommend` - Get tactical recommendations

## Testing the Service

See `HOW_TO_USE.md` for detailed usage examples.

Quick test:
```bash
# Health check
curl http://localhost:9696/health

# Analyze a team
curl -X POST http://localhost:9696/analyze \
  -H "Content-Type: application/json" \
  -d '{"team_name": "Barcelona"}'
```

## Service Demonstration

The service has been tested and is working correctly. See `example_usage.py` for a complete demonstration.

### Example Output:

**Analyzing Barcelona:**
- Archetype: 5
- Pass Completion: 87.3%
- Pressure Events: 134 per match
- Total Shots: 15.0 per match

**Recommendations for Barcelona vs Real Madrid:**
- Focus on defensive organization
- Use dribbles and direct attacks
- Engage in physical battles
- Use compact defensive shape

