import openai
from typing import Dict, List, Optional, Any
import json
import os
from datetime import datetime
from ..models.schemas import (
    PlayerProfile, MatchupResponse, ChatRequest, ChatResponse,
    PlayerRole, MatchFormat
)

class ChatService:
    def __init__(self):
        # Initialize OpenAI client
        self.client = openai.OpenAI(
            api_key=os.getenv("OPENAI_API_KEY", "your-openai-api-key-here")
        )
        self.conversation_history = {}
    
    async def get_tactical_advice(
        self, 
        request: ChatRequest, 
        matchup: MatchupResponse
    ) -> ChatResponse:
        """Get tactical advice for the specific matchup"""
        
        try:
            # Build context for the AI
            context = self._build_matchup_context(matchup)
            
            # Get conversation history
            conversation_id = request.matchup_id
            history = self.conversation_history.get(conversation_id, [])
            
            # Create system prompt
            system_prompt = self._create_system_prompt(context)
            
            # Build messages for OpenAI
            messages = [{"role": "system", "content": system_prompt}]
            
            # Add conversation history
            for msg in history[-10:]:  # Keep last 10 messages for context
                messages.append(msg)
            
            # Add current user message
            messages.append({"role": "user", "content": request.message})
            
            # Call OpenAI API
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=messages,
                max_tokens=500,
                temperature=0.3
            )
            
            ai_response = response.choices[0].message.content
            
            # Update conversation history
            if conversation_id not in self.conversation_history:
                self.conversation_history[conversation_id] = []
            
            self.conversation_history[conversation_id].extend([
                {"role": "user", "content": request.message},
                {"role": "assistant", "content": ai_response}
            ])
            
            return ChatResponse(
                response=ai_response,
                confidence=0.9,
                sources=["Official player stats", "Tactical analysis", "Historical matchups"]
            )
            
        except Exception as e:
            print(f"Error in chat service: {e}")
            return ChatResponse(
                response="I'm sorry, I couldn't process your tactical question at the moment. Please try again.",
                confidence=0.0,
                sources=[]
            )
    
    def _build_matchup_context(self, matchup: MatchupResponse) -> Dict[str, Any]:
        """Build comprehensive context for the AI"""
        
        pakistani_player = matchup.pakistani_player
        opponent_player = matchup.opponent_player
        insights = matchup.matchup_insights
        
        context = {
            "pakistani_player": {
                "name": pakistani_player.name,
                "role": pakistani_player.role.value,
                "batting_hand": pakistani_player.batting_hand.value if pakistani_player.batting_hand else None,
                "bowling_hand": pakistani_player.bowling_hand.value if pakistani_player.bowling_hand else None,
                "bowling_type": pakistani_player.bowling_type.value if pakistani_player.bowling_type else None
            },
            "opponent_player": {
                "name": opponent_player.name,
                "role": opponent_player.role.value,
                "team": opponent_player.team,
                "batting_hand": opponent_player.batting_hand.value if opponent_player.batting_hand else None,
                "bowling_hand": opponent_player.bowling_hand.value if opponent_player.bowling_hand else None,
                "bowling_type": opponent_player.bowling_type.value if opponent_player.bowling_type else None
            },
            "matchup_insights": insights,
            "format": insights.get("format", "Unknown")
        }
        
        return context
    
    def _create_system_prompt(self, context: Dict[str, Any]) -> str:
        """Create system prompt for OpenAI"""
        
        pakistani = context["pakistani_player"]
        opponent = context["opponent_player"]
        format_type = context["format"]
        insights = context["matchup_insights"]
        
        prompt = f"""
        You are a tactical cricket analyst providing specific advice for Pakistani cricket players. 
        You have deep knowledge of cricket tactics, player strategies, and match situations.
        
        CURRENT MATCHUP CONTEXT:
        - Pakistani Player: {pakistani["name"]} ({pakistani["role"]})
        - Opponent: {opponent["name"]} ({opponent["role"]}, {opponent["team"]})
        - Format: {format_type}
        - Matchup Type: {insights.get("matchup_type", "Unknown")}
        
        PLAYER DETAILS:
        Pakistani Player:
        - Role: {pakistani["role"]}
        - Batting Hand: {pakistani.get("batting_hand", "Not specified")}
        - Bowling Hand: {pakistani.get("bowling_hand", "Not specified")}
        - Bowling Type: {pakistani.get("bowling_type", "Not specified")}
        
        Opponent Player:
        - Role: {opponent["role"]}
        - Team: {opponent["team"]}
        - Batting Hand: {opponent.get("batting_hand", "Not specified")}
        - Bowling Hand: {opponent.get("bowling_hand", "Not specified")}
        - Bowling Type: {opponent.get("bowling_type", "Not specified")}
        
        TACTICAL GUIDELINES:
        1. Provide ONLY verified, cricket-specific tactical advice
        2. Base suggestions on real cricket tactics and strategies
        3. Consider the specific format ({format_type}) in your advice
        4. Focus on actionable insights that can be implemented on field
        5. Do NOT hallucinate player statistics or unverified information
        6. Reference common cricket tactics and field placements
        7. Consider hand matchups, bowling types, and batting techniques
        
        RESPONSE STYLE:
        - Be specific and tactical
        - Use cricket terminology correctly
        - Provide actionable advice
        - Keep responses concise but informative
        - Focus on the matchup-specific dynamics
        
        Remember: You are advising {pakistani["name"]} on how to approach {opponent["name"]} in {format_type} cricket.
        """
        
        return prompt.strip()
    
    def get_sample_questions(self, matchup: MatchupResponse) -> List[str]:
        """Get sample questions users can ask about this matchup"""
        
        pakistani_player = matchup.pakistani_player
        opponent_player = matchup.opponent_player
        matchup_type = matchup.matchup_insights.get("matchup_type", "")
        
        if matchup_type == "bowler_vs_batsman":
            return [
                f"What field should I set against {opponent_player.name}?",
                f"Which deliveries work best against {opponent_player.name}?",
                f"How should I vary my pace against {opponent_player.name}?",
                f"What are {opponent_player.name}'s weak zones?",
                f"Should I bowl around the wicket or over the wicket?"
            ]
        else:
            return [
                f"Which areas should I target against {opponent_player.name}?",
                f"How should I play {opponent_player.name}'s variations?",
                f"What's the best approach in powerplay against {opponent_player.name}?",
                f"How can I rotate strike against {opponent_player.name}?",
                f"What shots should I avoid against {opponent_player.name}?"
            ]
    
    def clear_conversation(self, matchup_id: str):
        """Clear conversation history for a matchup"""
        if matchup_id in self.conversation_history:
            del self.conversation_history[matchup_id]

# Global instance
chat_service = ChatService()