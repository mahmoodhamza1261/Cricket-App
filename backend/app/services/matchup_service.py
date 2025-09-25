from typing import Dict, List, Optional, Any, Tuple
from ..models.schemas import (
    PlayerProfile, PlayerRole, MatchupRequest, MatchupResponse,
    BatsmanProfile, BowlerProfile, MatchFormat
)
from .cricket_service import cricket_service

class MatchupService:
    def __init__(self):
        self.matchup_cache = {}
    
    async def create_matchup(self, request: MatchupRequest) -> MatchupResponse:
        """Create a new matchup between Pakistani player and opponent"""
        
        # Get Pakistani squad
        pakistan_squad = await cricket_service.get_pakistan_squad(request.format)
        pakistani_player = next(
            (p for p in pakistan_squad if p.name.lower() == request.pakistani_player.lower()), 
            None
        )
        
        if not pakistani_player:
            # Try searching online
            pakistani_player = await cricket_service.search_player_online(
                request.pakistani_player, "Pakistan"
            )
        
        # Get opponent squad
        opponent_squad = await cricket_service.get_team_squad(request.opponent_team, request.format)
        opponent_player = next(
            (p for p in opponent_squad if p.name.lower() == request.opponent_player.lower()), 
            None
        )
        
        if not opponent_player:
            # Try searching online
            opponent_player = await cricket_service.search_player_online(
                request.opponent_player, request.opponent_team
            )
        
        if not pakistani_player or not opponent_player:
            raise ValueError("Could not find player profiles")
        
        # Validate role-based matchup
        if not self._is_valid_matchup(pakistani_player.role, opponent_player.role):
            raise ValueError(f"Invalid matchup: {pakistani_player.role} cannot face {opponent_player.role}")
        
        # Generate matchup insights
        insights = self._generate_matchup_insights(pakistani_player, opponent_player, request.format)
        tactical_summary = self._generate_tactical_summary(pakistani_player, opponent_player, insights)
        
        return MatchupResponse(
            pakistani_player=pakistani_player,
            opponent_player=opponent_player,
            matchup_insights=insights,
            tactical_summary=tactical_summary
        )
    
    def _is_valid_matchup(self, pakistani_role: PlayerRole, opponent_role: PlayerRole) -> bool:
        """Validate that the matchup follows bowler vs batsman rules"""
        bowling_roles = {PlayerRole.BOWLER, PlayerRole.ALL_ROUNDER}
        batting_roles = {PlayerRole.BATSMAN, PlayerRole.WICKET_KEEPER, PlayerRole.ALL_ROUNDER}
        
        # Pakistani bowler vs opponent batsman/keeper
        if pakistani_role in bowling_roles and opponent_role in batting_roles:
            return True
        
        # Pakistani batsman/keeper vs opponent bowler
        if pakistani_role in batting_roles and opponent_role in bowling_roles:
            return True
        
        return False
    
    def _generate_matchup_insights(
        self, 
        pakistani_player: PlayerProfile, 
        opponent_player: PlayerProfile, 
        format: MatchFormat
    ) -> Dict[str, Any]:
        """Generate specific matchup insights based on player profiles"""
        
        insights = {
            "format": format.value,
            "matchup_type": self._get_matchup_type(pakistani_player.role, opponent_player.role),
            "key_factors": [],
            "tactical_advantages": [],
            "areas_of_concern": [],
            "recommended_strategies": []
        }
        
        if pakistani_player.role in [PlayerRole.BOWLER, PlayerRole.ALL_ROUNDER] and pakistani_player.bowling_type:
            # Pakistani bowler vs opponent batsman
            insights.update(self._bowler_vs_batsman_insights(pakistani_player, opponent_player, format))
        else:
            # Pakistani batsman vs opponent bowler
            insights.update(self._batsman_vs_bowler_insights(pakistani_player, opponent_player, format))
        
        return insights
    
    def _bowler_vs_batsman_insights(
        self, 
        bowler: PlayerProfile, 
        batsman: PlayerProfile, 
        format: MatchFormat
    ) -> Dict[str, Any]:
        """Generate insights for bowler vs batsman matchup"""
        
        insights = {}
        
        # Predefined insights based on common matchups
        if bowler.bowling_type and batsman.batting_hand:
            insights["hand_matchup"] = self._analyze_hand_matchup(
                bowler.bowling_hand, bowler.bowling_type, batsman.batting_hand
            )
        
        # Format-specific strategies
        if format == MatchFormat.T20:
            insights["powerplay_strategy"] = [
                "Aggressive line and length in first 6 overs",
                "Use variations to prevent free hits",
                "Target specific zones based on field restrictions"
            ]
            insights["death_overs_strategy"] = [
                "Focus on yorkers and slower balls",
                "Vary pace to disrupt timing",
                "Bowl to field strengths"
            ]
        elif format == MatchFormat.ODI:
            insights["middle_overs_strategy"] = [
                "Build pressure through tight lines",
                "Use field changes to create opportunities",
                "Target weakness in rotation of strike"
            ]
        else:  # Test
            insights["session_strategy"] = [
                "Build pressure through consistent line and length",
                "Use reverse swing and spin conditions",
                "Target specific batting positions"
            ]
        
        return insights
    
    def _batsman_vs_bowler_insights(
        self, 
        batsman: PlayerProfile, 
        bowler: PlayerProfile, 
        format: MatchFormat
    ) -> Dict[str, Any]:
        """Generate insights for batsman vs bowler matchup"""
        
        insights = {}
        
        # Predefined insights based on common matchups
        if batsman.batting_hand and bowler.bowling_type:
            insights["approach_strategy"] = self._analyze_batting_approach(
                batsman.batting_hand, bowler.bowling_type, bowler.bowling_hand
            )
        
        # Format-specific strategies
        if format == MatchFormat.T20:
            insights["scoring_opportunities"] = [
                "Identify boundary scoring areas",
                "Plan for powerplay maximization",
                "Target weaker bowling variations"
            ]
        elif format == MatchFormat.ODI:
            insights["innings_building"] = [
                "Focus on strike rotation",
                "Build partnerships",
                "Accelerate in final overs"
            ]
        else:  # Test
            insights["session_approach"] = [
                "Patience and shot selection",
                "Occupy crease and tire bowlers",
                "Capitalize on loose deliveries"
            ]
        
        return insights
    
    def _analyze_hand_matchup(
        self, 
        bowling_hand: Optional[str], 
        bowling_type: str, 
        batting_hand: str
    ) -> Dict[str, str]:
        """Analyze the hand matchup dynamics"""
        
        matchups = {
            ("left", "pace", "right"): "Natural angle creates challenges for right-hander",
            ("left", "pace", "left"): "Coming into the batsman, use variations",
            ("right", "pace", "right"): "Same side advantage, use angle and seam",
            ("right", "pace", "left"): "Across the batsman, target off-stump",
            ("left", "spin", "right"): "Turn away from right-hander creates opportunities",
            ("left", "spin", "left"): "Into the pads, target leg-stump",
            ("right", "spin", "right"): "Away from the bat, create doubt",
            ("right", "spin", "left"): "Into the left-hander, attack stumps"
        }
        
        key = (bowling_hand, bowling_type, batting_hand)
        advantage = matchups.get(key, "Standard matchup - focus on line and length")
        
        return {
            "advantage": advantage,
            "key_delivery": self._get_key_delivery(bowling_hand, bowling_type, batting_hand)
        }
    
    def _analyze_batting_approach(
        self, 
        batting_hand: str, 
        bowling_type: str, 
        bowling_hand: Optional[str]
    ) -> List[str]:
        """Analyze batting approach against specific bowling"""
        
        approaches = []
        
        if bowling_type == "pace":
            if batting_hand == "right":
                approaches.extend([
                    "Watch the ball closely off the hand",
                    "Play late and close to body",
                    "Use the pace for scoring"
                ])
            else:
                approaches.extend([
                    "Get into line early",
                    "Use wrists for placement",
                    "Counter attack with quick singles"
                ])
        else:  # spin
            if batting_hand == "right":
                approaches.extend([
                    "Use feet to get to pitch",
                    "Play with the turn",
                    "Sweep judiciously"
                ])
            else:
                approaches.extend([
                    "Stay back and cut late",
                    "Use reach for full deliveries",
                    "Rotate strike consistently"
                ])
        
        return approaches
    
    def _get_key_delivery(self, bowling_hand: Optional[str], bowling_type: str, batting_hand: str) -> str:
        """Get the key delivery for this matchup"""
        
        key_deliveries = {
            ("left", "pace", "right"): "Inswinger targeting off-stump",
            ("left", "pace", "left"): "Short ball followed by full delivery",
            ("right", "pace", "right"): "Away seamer or cutter",
            ("right", "pace", "left"): "Bouncer followed by yorker",
            ("left", "spin", "right"): "Arm ball or straighter one",
            ("left", "spin", "left"): "Sharp turner into the pads",
            ("right", "spin", "right"): "Off-break or doosra",
            ("right", "spin", "left"): "Leg-break or googly"
        }
        
        key = (bowling_hand, bowling_type, batting_hand)
        return key_deliveries.get(key, "Well-directed line and length")
    
    def _get_matchup_type(self, pakistani_role: PlayerRole, opponent_role: PlayerRole) -> str:
        """Get the type of matchup"""
        bowling_roles = {PlayerRole.BOWLER, PlayerRole.ALL_ROUNDER}
        batting_roles = {PlayerRole.BATSMAN, PlayerRole.WICKET_KEEPER, PlayerRole.ALL_ROUNDER}
        
        if pakistani_role in bowling_roles and opponent_role in batting_roles:
            return "bowler_vs_batsman"
        elif pakistani_role in batting_roles and opponent_role in bowling_roles:
            return "batsman_vs_bowler"
        else:
            return "unknown"
    
    def _generate_tactical_summary(
        self, 
        pakistani_player: PlayerProfile, 
        opponent_player: PlayerProfile, 
        insights: Dict[str, Any]
    ) -> str:
        """Generate a tactical summary for the matchup"""
        
        matchup_type = insights.get("matchup_type", "")
        format_name = insights.get("format", "")
        
        if matchup_type == "bowler_vs_batsman":
            summary = f"""
            **{pakistani_player.name} vs {opponent_player.name} - {format_name} Analysis**
            
            As {pakistani_player.name}, you have a tactical opportunity against {opponent_player.name}. 
            Focus on exploiting the natural advantages of your bowling style against their batting approach.
            
            Key strategic elements to consider:
            - Hand matchup dynamics favor specific delivery types
            - Field positioning should complement your bowling strengths
            - Vary your attack based on match situation and format requirements
            
            This matchup requires precision and tactical awareness to maximize your effectiveness.
            """
        else:
            summary = f"""
            **{pakistani_player.name} vs {opponent_player.name} - {format_name} Analysis**
            
            As {pakistani_player.name}, you need to be strategic against {opponent_player.name}'s bowling. 
            Understanding their strengths and weaknesses will give you the tactical edge.
            
            Key batting elements to focus on:
            - Shot selection based on bowling type and field settings
            - Rotation of strike to build pressure
            - Identification of scoring opportunities
            
            This matchup requires patience, technique, and smart game awareness.
            """
        
        return summary.strip()

# Global instance
matchup_service = MatchupService()