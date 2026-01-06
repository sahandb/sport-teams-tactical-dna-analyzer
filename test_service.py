"""
Simple test script for the API service
Run this after starting the service with: python predict.py
"""

import requests
import json

BASE_URL = "http://localhost:9696"

def test_health():
    """Test health endpoint"""
    print("Testing /health endpoint...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print()

def test_teams():
    """Test teams list endpoint"""
    print("Testing /teams endpoint...")
    response = requests.get(f"{BASE_URL}/teams")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Found {len(data.get('teams', []))} teams")
    print("Sample teams:")
    for team in data.get('teams', [])[:5]:
        print(f"  - {team['team_name']} (ID: {team['team_id']}, Archetype: {team['archetype']})")
    print()

def test_analyze():
    """Test analyze endpoint"""
    print("Testing /analyze endpoint...")
    payload = {"team_name": "Barcelona"}
    response = requests.post(f"{BASE_URL}/analyze", json=payload)
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print()

def test_recommend():
    """Test recommend endpoint"""
    print("Testing /recommend endpoint...")
    payload = {
        "team_name": "Barcelona",
        "opponent_name": "Real Madrid"
    }
    response = requests.post(f"{BASE_URL}/recommend", json=payload)
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print()

if __name__ == "__main__":
    print("Testing Team DNA Extractor API")
    print("=" * 50)
    print()
    
    try:
        test_health()
        test_teams()
        test_analyze()
        test_recommend()
        print("All tests completed!")
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to the service.")
        print("Please make sure the service is running: python predict.py")
    except Exception as e:
        print(f"Error: {e}")



