from fastapi import APIRouter, HTTPException
from typing import Dict, Any
from ..models.schemas import MatchupRequest, MatchupResponse
from ..services.matchup_service import matchup_service

router = APIRouter(prefix="/matchup", tags=["matchup"])

@router.post("/create", response_model=MatchupResponse)
async def create_matchup(request: MatchupRequest):
    """Create a new matchup between Pakistani player and opponent"""
    try:
        matchup = await matchup_service.create_matchup(request)
        return matchup
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating matchup: {str(e)}")

@router.get("/validate/{pakistani_role}/{opponent_role}")
async def validate_matchup(pakistani_role: str, opponent_role: str) -> Dict[str, Any]:
    """Validate if the matchup between player roles is allowed"""
    try:
        from ..models.schemas import PlayerRole
        
        # Convert string roles to enum
        pak_role = PlayerRole(pakistani_role)
        opp_role = PlayerRole(opponent_role)
        
        # Check if valid matchup
        bowling_roles = {PlayerRole.BOWLER, PlayerRole.ALL_ROUNDER}
        batting_roles = {PlayerRole.BATSMAN, PlayerRole.WICKET_KEEPER, PlayerRole.ALL_ROUNDER}
        
        is_valid = False
        reason = ""
        
        # Pakistani bowler vs opponent batsman
        if pak_role in bowling_roles and opp_role in batting_roles:
            is_valid = True
            reason = "Bowler vs batsman matchup is valid"
        # Pakistani batsman vs opponent bowler
        elif pak_role in batting_roles and opp_role in bowling_roles:
            is_valid = True
            reason = "Batsman vs bowler matchup is valid"
        else:
            reason = "Invalid matchup: Only bowler vs batsman or batsman vs bowler allowed"
        
        return {
            "valid": is_valid,
            "reason": reason,
            "matchup_type": "bowler_vs_batsman" if pak_role in bowling_roles else "batsman_vs_bowler"
        }
    
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid player role provided")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error validating matchup: {str(e)}")