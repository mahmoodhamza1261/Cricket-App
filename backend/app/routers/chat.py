from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
from ..models.schemas import ChatRequest, ChatResponse, MatchupResponse
from ..services.chat_service import chat_service
import json

router = APIRouter(prefix="/chat", tags=["chat"])

# Store matchup data for chat context (in production, use a proper database)
matchup_store: Dict[str, MatchupResponse] = {}

@router.post("/advice", response_model=ChatResponse)
async def get_tactical_advice(request: ChatRequest):
    """Get tactical advice for a specific matchup"""
    try:
        # Get matchup from store
        matchup = matchup_store.get(request.matchup_id)
        if not matchup:
            raise HTTPException(status_code=404, detail="Matchup not found")
        
        # Get advice from chat service
        response = await chat_service.get_tactical_advice(request, matchup)
        return response
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting tactical advice: {str(e)}")

@router.post("/store-matchup/{matchup_id}")
async def store_matchup(matchup_id: str, matchup: MatchupResponse):
    """Store matchup data for chat context"""
    try:
        matchup_store[matchup_id] = matchup
        return {"status": "success", "message": f"Matchup {matchup_id} stored successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error storing matchup: {str(e)}")

@router.get("/sample-questions/{matchup_id}", response_model=List[str])
async def get_sample_questions(matchup_id: str):
    """Get sample questions for a matchup"""
    try:
        matchup = matchup_store.get(matchup_id)
        if not matchup:
            raise HTTPException(status_code=404, detail="Matchup not found")
        
        questions = chat_service.get_sample_questions(matchup)
        return questions
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting sample questions: {str(e)}")

@router.delete("/clear-conversation/{matchup_id}")
async def clear_conversation(matchup_id: str):
    """Clear conversation history for a matchup"""
    try:
        chat_service.clear_conversation(matchup_id)
        return {"status": "success", "message": f"Conversation for {matchup_id} cleared"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error clearing conversation: {str(e)}")

@router.get("/matchup/{matchup_id}", response_model=MatchupResponse)
async def get_stored_matchup(matchup_id: str):
    """Get stored matchup data"""
    matchup = matchup_store.get(matchup_id)
    if not matchup:
        raise HTTPException(status_code=404, detail="Matchup not found")
    return matchup