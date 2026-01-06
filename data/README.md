# Data Directory

This directory will contain the StatsBomb Open Data.

## Setup Instructions

The StatsBomb data is located in the parent directory at `../open-data/`

You can either:
1. Create a symlink to the open-data directory
2. Copy the data here
3. Use statsbombpy to download data programmatically

## Data Structure

StatsBomb Open Data includes:
- `competitions.json` - List of competitions and seasons
- `matches/` - Match metadata organized by competition/season
- `events/` - Detailed event data for each match
- `lineups/` - Team lineups for each match
- `three-sixty/` - 360-degree tracking data (selected matches)



