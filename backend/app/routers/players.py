from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
from ..models.schemas import (
    PlayerProfile, Squad, MatchFormat, PlayerSearchRequest, PlayerSearchResponse
)
from ..services.cricket_service import cricket_service

router = APIRouter(prefix="/players", tags=["players"])

def serialize_player_profile(player: PlayerProfile) -> Dict[str, Any]:
    """Safely serialize player profile, handling None enum values"""
    player_dict = {
        "name": player.name,
        "role": player.role.value if player.role else None,
        "team": player.team,
        "verified": player.verified,
        "profile_data": player.profile_data
    }
    
    # Only add optional fields if they exist and are not None
    if player.batting_hand:
        player_dict["batting_hand"] = player.batting_hand.value
    if player.bowling_hand:
        player_dict["bowling_hand"] = player.bowling_hand.value
    if player.bowling_type:
        player_dict["bowling_type"] = player.bowling_type.value
    
    return player_dict

@router.get("/pakistan-squad/{format}")
async def get_pakistan_squad(format: MatchFormat):
    """Get current Pakistan squad for specified format"""
    try:
        squad = await cricket_service.get_pakistan_squad(format)
        return [serialize_player_profile(player) for player in squad]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching Pakistan squad: {str(e)}")

@router.get("/team-squad/{team}/{format}")
async def get_team_squad(team: str, format: MatchFormat):
    """Get current squad for any team and format"""
    try:
        squad = await cricket_service.get_team_squad(team, format)
        if not squad:
            raise HTTPException(status_code=404, detail=f"Squad not found for {team} in {format.value} format")
        return [serialize_player_profile(player) for player in squad]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching team squad: {str(e)}")

@router.post("/search", response_model=PlayerSearchResponse)
async def search_player(request: PlayerSearchRequest):
    """Search for a player online and add to squad if found"""
    try:
        player = await cricket_service.search_player_online(request.name, request.team)
        
        if player:
            return PlayerSearchResponse(
                found=True,
                player=player,
                sources=["Cricinfo", "Cricbuzz"],
                confidence=0.9
            )
        else:
            return PlayerSearchResponse(
                found=False,
                sources=[],
                confidence=0.0
            )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error searching player: {str(e)}")

@router.get("/teams", response_model=List[str])
async def get_available_teams():
    """Get list of available teams"""
    # In production, this would be fetched from API or database
    return [
        "India",
        "Australia", 
        "England",
        "New Zealand",
        "South Africa",
        "West Indies",
        "Sri Lanka",
        "Bangladesh",
        "Afghanistan",
        "Ireland",
        "Zimbabwe",
        "Netherlands"
    ]

@router.get("/formats", response_model=List[str])
async def get_available_formats():
    """Get list of available cricket formats"""
    return [format.value for format in MatchFormat]