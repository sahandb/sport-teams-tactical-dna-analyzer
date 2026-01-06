"""
Example usage of Team DNA Extractor API
Run this after starting the service with: python predict.py
"""

import requests
import json

BASE_URL = "http://localhost:9696"

def print_section(title):
    """Print a formatted section header"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)

def example_1_list_teams():
    """Example 1: List all available teams"""
    print_section("Example 1: List All Teams")
    
    response = requests.get(f"{BASE_URL}/teams")
    data = response.json()
    
    print(f"Found {len(data['teams'])} teams:\n")
    for team in data['teams'][:10]:  # Show first 10
        print(f"  • {team['team_name']:30} (ID: {team['team_id']:3}, Archetype: {team['archetype']})")
    if len(data['teams']) > 10:
        print(f"  ... and {len(data['teams']) - 10} more")

def example_2_analyze_team():
    """Example 2: Analyze a team's tactical DNA"""
    print_section("Example 2: Analyze Team Tactical DNA")
    
    team_name = "Barcelona"
    print(f"Analyzing: {team_name}\n")
    
    response = requests.post(f"{BASE_URL}/analyze", json={"team_name": team_name})
    data = response.json()
    
    print(f"Team: {data['team_name']}")
    print(f"Archetype: {data['archetype']}")
    print(f"\nTactical Profile:")
    profile = data['tactical_profile']
    print(f"  • Pass Completion Rate: {profile['pass_completion_rate']:.1%}")
    print(f"  • Average Pass Length: {profile['avg_pass_length']:.1f} meters")
    print(f"  • Pressure Events: {profile['pressure_events']:.0f} per match")
    print(f"  • Total Shots: {profile['total_shots']:.1f} per match")
    print(f"  • Formation: {profile['formation']}")
    print(f"  • Matches Analyzed: {data['num_matches']}")

def example_3_get_recommendations():
    """Example 3: Get tactical recommendations"""
    print_section("Example 3: Get Tactical Recommendations")
    
    your_team = "Barcelona"
    opponent = "Real Madrid"
    
    print(f"Your Team: {your_team}")
    print(f"Opponent: {opponent}\n")
    
    response = requests.post(
        f"{BASE_URL}/recommend",
        json={
            "team_name": your_team,
            "opponent_name": opponent
        }
    )
    data = response.json()
    
    print(f"Your Archetype: {data['your_team']['archetype']}")
    print(f"Opponent Archetype: {data['opponent']['archetype']}\n")
    
    recs = data['recommendations']
    
    if recs['opponent_strengths']:
        print("Opponent Strengths:")
        for strength in recs['opponent_strengths']:
            print(f"  ✓ {strength}")
    
    if recs['opponent_weaknesses']:
        print("\nOpponent Weaknesses:")
        for weakness in recs['opponent_weaknesses']:
            print(f"  ✗ {weakness}")
    
    if recs['tactical_suggestions']:
        print("\nTactical Recommendations:")
        for i, suggestion in enumerate(recs['tactical_suggestions'], 1):
            print(f"  {i}. {suggestion}")

def example_4_compare_teams():
    """Example 4: Compare multiple teams"""
    print_section("Example 4: Compare Teams")
    
    teams_to_compare = ["Barcelona", "Real Madrid", "Atlético Madrid"]
    
    print("Comparing teams:\n")
    for team_name in teams_to_compare:
        response = requests.post(f"{BASE_URL}/analyze", json={"team_name": team_name})
        data = response.json()
        profile = data['tactical_profile']
        
        print(f"{team_name}:")
        print(f"  Archetype: {data['archetype']}")
        print(f"  Pass Completion: {profile['pass_completion_rate']:.1%}")
        print(f"  Pressure Events: {profile['pressure_events']:.0f}")
        print(f"  Total Shots: {profile['total_shots']:.1f}")
        print()

def main():
    """Run all examples"""
    print("\n" + "=" * 60)
    print("  TEAM DNA EXTRACTOR - USAGE EXAMPLES")
    print("=" * 60)
    print("\nMake sure the service is running: python predict.py")
    print("Then run this script in another terminal.\n")
    
    try:
        # Check if service is running
        response = requests.get(f"{BASE_URL}/health", timeout=2)
        if response.status_code != 200:
            print("❌ Service is not responding correctly")
            return
    except requests.exceptions.ConnectionError:
        print("❌ ERROR: Cannot connect to the service!")
        print("\nPlease start the service first:")
        print("  1. Open a terminal")
        print("  2. cd team-dna-extractor")
        print("  3. mamba activate team-dna-extractor")
        print("  4. python predict.py")
        print("\nThen run this script again in another terminal.")
        return
    
    # Run examples
    example_1_list_teams()
    example_2_analyze_team()
    example_3_get_recommendations()
    example_4_compare_teams()
    
    print_section("Examples Complete!")
    print("\nYou can also use curl or any HTTP client:")
    print("\n  curl -X POST http://localhost:9696/analyze \\")
    print("    -H 'Content-Type: application/json' \\")
    print("    -d '{\"team_name\": \"Barcelona\"}'")

if __name__ == "__main__":
    main()



