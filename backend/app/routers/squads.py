from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
from ..models.schemas import Squad, MatchFormat, PlayerProfile
from ..services.cricket_service import cricket_service

router = APIRouter(prefix="/squads", tags=["squads"])

@router.get("/pakistan/{format}", response_model=Squad)
async def get_pakistan_squad_detailed(format: MatchFormat):
    """Get detailed Pakistan squad information"""
    try:
        players = await cricket_service.get_pakistan_squad(format)
        
        return Squad(
            team="Pakistan",
            format=format,
            players=players,
            last_updated="2025-09-25"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching squad: {str(e)}")

@router.get("/{team}/{format}", response_model=Squad)
async def get_team_squad_detailed(team: str, format: MatchFormat):
    """Get detailed squad information for any team"""
    try:
        players = await cricket_service.get_team_squad(team, format)
        
        if not players:
            raise HTTPException(status_code=404, detail=f"Squad not found for {team}")
        
        return Squad(
            team=team,
            format=format,
            players=players,
            last_updated="2025-09-25"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching squad: {str(e)}")

@router.get("/", response_model=List[Dict[str, Any]])
async def get_all_available_squads():
    """Get list of all available team squads by format"""
    try:
        teams = await cricket_service.get_available_teams() if hasattr(cricket_service, 'get_available_teams') else [
            "Pakistan", "India", "Australia", "England", "New Zealand", 
            "South Africa", "West Indies", "Sri Lanka", "Bangladesh", 
            "Afghanistan", "Ireland", "Zimbabwe", "Netherlands"
        ]
        
        formats = ["Test", "ODI", "T20"]
        
        available_squads = []
        for team in teams:
            for format in formats:
                available_squads.append({
                    "team": team,
                    "format": format,
                    "endpoint": f"/squads/{team}/{format}"
                })
        
        return available_squads
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching squad list: {str(e)}")

@router.get("/compare/{team1}/{team2}/{format}")
async def compare_squads(team1: str, team2: str, format: MatchFormat):
    """Compare two team squads for the given format"""
    try:
        squad1 = await cricket_service.get_team_squad(team1, format)
        squad2 = await cricket_service.get_team_squad(team2, format)
        
        if not squad1:
            raise HTTPException(status_code=404, detail=f"Squad not found for {team1}")
        if not squad2:
            raise HTTPException(status_code=404, detail=f"Squad not found for {team2}")
        
        # Analyze squads
        comparison = {
            "team1": {
                "name": team1,
                "total_players": len(squad1),
                "batsmen": len([p for p in squad1 if p.role in ["batsman", "wicket_keeper"]]),
                "bowlers": len([p for p in squad1 if p.role in ["bowler"]]),
                "all_rounders": len([p for p in squad1 if p.role == "all_rounder"]),
                "players": squad1
            },
            "team2": {
                "name": team2,
                "total_players": len(squad2),
                "batsmen": len([p for p in squad2 if p.role in ["batsman", "wicket_keeper"]]),
                "bowlers": len([p for p in squad2 if p.role in ["bowler"]]),
                "all_rounders": len([p for p in squad2 if p.role == "all_rounder"]),
                "players": squad2
            },
            "format": format.value,
            "comparison_date": "2025-09-25"
        }
        
        return comparison
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error comparing squads: {str(e)}")