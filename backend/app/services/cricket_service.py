import httpx
import asyncio
from bs4 import BeautifulSoup
from typing import List, Dict, Optional, Any
import json
import re
from ..models.schemas import (
    PlayerProfile, Squad, MatchFormat, PlayerRole, 
    BattingHand, BowlingType, BatsmanProfile, BowlerProfile
)

class CricketDataService:
    def __init__(self):
        self.base_urls = {
            "cricinfo": "https://www.espncricinfo.com",
            "cricbuzz": "https://www.cricbuzz.com",
            "icc": "https://www.icc-cricket.com"
        }
        self.pakistan_squad_cache = {}
        self.team_squad_cache = {}
    
    async def get_pakistan_squad(self, format: MatchFormat) -> List[PlayerProfile]:
        """Get current Pakistan squad for the specified format"""
        cache_key = f"pakistan_{format.value}"
        
        if cache_key in self.pakistan_squad_cache:
            return self.pakistan_squad_cache[cache_key]
        
        # For now, using predefined squads - in production, this would fetch from APIs
        squad_data = self._get_pakistan_squad_data(format)
        squad = [PlayerProfile(**player) for player in squad_data]
        
        self.pakistan_squad_cache[cache_key] = squad
        return squad
    
    async def get_team_squad(self, team: str, format: MatchFormat) -> List[PlayerProfile]:
        """Get current squad for any team"""
        cache_key = f"{team}_{format.value}"
        
        if cache_key in self.team_squad_cache:
            return self.team_squad_cache[cache_key]
        
        # For now, using predefined squads - in production, this would fetch from APIs
        squad_data = self._get_team_squad_data(team, format)
        squad = [PlayerProfile(**player) for player in squad_data]
        
        self.team_squad_cache[cache_key] = squad
        return squad
    
    async def search_player_online(self, name: str, team: str) -> Optional[PlayerProfile]:
        """Search for player details using AI-powered search"""
        try:
            # Use OpenAI to validate and get player information
            player_data = await self._search_with_openai(name, team)
            
            if player_data:
                return PlayerProfile(**player_data)
            
            return None
        except Exception as e:
            print(f"Error searching player online: {e}")
            return None
    
    async def _search_with_openai(self, name: str, team: str) -> Optional[Dict]:
        """Use OpenAI to search and validate cricket player information"""
        try:
            import openai
            import os
            
            client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
            
            prompt = f"""
            You are a cricket database expert. I need information about a cricket player named "{name}" who might play for "{team}".
            
            Please provide the following information if this is a real cricket player:
            1. Full name (corrected spelling if needed)
            2. Team (confirm if they play/have played for {team})
            3. Primary role (batsman, bowler, all_rounder, wicket_keeper)
            4. Batting hand (left or right)
            5. Bowling type (pace, spin, medium_pace) - if applicable
            6. Bowling hand (left or right) - if applicable
            7. Whether this player has represented {team} in international cricket
            
            Respond in JSON format like this:
            {{
                "found": true/false,
                "name": "Corrected Full Name",
                "team": "{team}",
                "role": "batsman/bowler/all_rounder/wicket_keeper",
                "batting_hand": "left/right",
                "bowling_hand": "left/right",
                "bowling_type": "pace/spin/medium_pace",
                "verified": true/false,
                "reason": "Explanation if not found or not verified"
            }}
            
            Only set "found" to true if this is a real cricket player. Only set "verified" to true if they have actually represented {team} in international cricket.
            If you're not sure or the player doesn't exist, set "found" to false.
            """
            
            response = client.chat.completions.create(
                model="gpt-4",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=300,
                temperature=0.1
            )
            
            import json
            ai_response = response.choices[0].message.content.strip()
            
            # Try to parse JSON response
            try:
                player_info = json.loads(ai_response)
            except json.JSONDecodeError:
                # If JSON parsing fails, try to extract JSON from the response
                import re
                json_match = re.search(r'\{.*\}', ai_response, re.DOTALL)
                if json_match:
                    player_info = json.loads(json_match.group())
                else:
                    return None
            
            if player_info.get("found") and player_info.get("verified"):
                # Map the response to our PlayerProfile format
                from ..models.schemas import PlayerRole, BattingHand, BowlingType
                
                role_mapping = {
                    "batsman": PlayerRole.BATSMAN,
                    "bowler": PlayerRole.BOWLER,
                    "all_rounder": PlayerRole.ALL_ROUNDER,
                    "wicket_keeper": PlayerRole.WICKET_KEEPER
                }
                
                batting_hand_mapping = {
                    "left": BattingHand.LEFT,
                    "right": BattingHand.RIGHT
                }
                
                bowling_type_mapping = {
                    "pace": BowlingType.PACE,
                    "spin": BowlingType.SPIN,
                    "medium_pace": BowlingType.MEDIUM_PACE
                }
                
                return {
                    "name": player_info.get("name", name),
                    "role": role_mapping.get(player_info.get("role", "batsman").lower(), PlayerRole.BATSMAN),
                    "team": team,
                    "batting_hand": batting_hand_mapping.get(player_info.get("batting_hand", "").lower()) if player_info.get("batting_hand") else None,
                    "bowling_hand": batting_hand_mapping.get(player_info.get("bowling_hand", "").lower()) if player_info.get("bowling_hand") else None,
                    "bowling_type": bowling_type_mapping.get(player_info.get("bowling_type", "").lower()) if player_info.get("bowling_type") else None,
                    "verified": True,
                    "profile_data": {
                        "source": "openai_search",
                        "search_query": name,
                        "ai_reasoning": player_info.get("reason", ""),
                        "last_updated": "2025-09-26"
                    }
                }
            
            return None
            
        except Exception as e:
            print(f"OpenAI search error: {e}")
            return None
    
    async def _search_cricinfo(self, name: str, team: str) -> Optional[Dict]:
        """Search player on ESPNCricinfo"""
        try:
            async with httpx.AsyncClient() as client:
                # This is a simplified implementation
                # In production, you'd use proper Cricinfo API endpoints
                search_url = f"{self.base_urls['cricinfo']}/search?q={name.replace(' ', '+')}"
                response = await client.get(search_url, timeout=10.0)
                
                if response.status_code == 200:
                    # Parse the response and extract player data
                    return self._parse_cricinfo_player_data(response.text, name, team)
        except Exception as e:
            print(f"Cricinfo search error: {e}")
            return None
    
    async def _search_cricbuzz(self, name: str, team: str) -> Optional[Dict]:
        """Search player on Cricbuzz"""
        try:
            async with httpx.AsyncClient() as client:
                # This is a simplified implementation
                search_url = f"{self.base_urls['cricbuzz']}/profiles/{name.lower().replace(' ', '-')}"
                response = await client.get(search_url, timeout=10.0)
                
                if response.status_code == 200:
                    return self._parse_cricbuzz_player_data(response.text, name, team)
        except Exception as e:
            print(f"Cricbuzz search error: {e}")
            return None
    
    def _parse_cricinfo_player_data(self, html: str, name: str, team: str) -> Optional[Dict]:
        """Parse player data from Cricinfo HTML"""
        # This is a simplified parser - would need more robust implementation
        try:
            soup = BeautifulSoup(html, 'html.parser')
            # Extract player information
            return {
                "name": name,
                "team": team,
                "role": PlayerRole.BATSMAN,  # Default, would parse from page
                "verified": True,
                "profile_data": {
                    "source": "cricinfo",
                    "last_updated": "2025-09-25"
                }
            }
        except Exception:
            return None
    
    def _parse_cricbuzz_player_data(self, html: str, name: str, team: str) -> Optional[Dict]:
        """Parse player data from Cricbuzz HTML"""
        # This is a simplified parser - would need more robust implementation
        try:
            soup = BeautifulSoup(html, 'html.parser')
            # Extract player information
            return {
                "name": name,
                "team": team,
                "role": PlayerRole.BATSMAN,  # Default, would parse from page
                "verified": True,
                "profile_data": {
                    "source": "cricbuzz",
                    "last_updated": "2025-09-25"
                }
            }
        except Exception:
            return None
    
    def _get_pakistan_squad_data(self, format: MatchFormat) -> List[Dict]:
        """Predefined Pakistan squad data - in production would fetch from API"""
        if format == MatchFormat.T20:
            return [
                {"name": "Babar Azam", "role": PlayerRole.BATSMAN, "team": "Pakistan", "batting_hand": BattingHand.RIGHT, "verified": True},
                {"name": "Mohammad Rizwan", "role": PlayerRole.WICKET_KEEPER, "team": "Pakistan", "batting_hand": BattingHand.RIGHT, "verified": True},
                {"name": "Fakhar Zaman", "role": PlayerRole.BATSMAN, "team": "Pakistan", "batting_hand": BattingHand.LEFT, "verified": True},
                {"name": "Shaheen Afridi", "role": PlayerRole.BOWLER, "team": "Pakistan", "bowling_hand": BattingHand.LEFT, "bowling_type": BowlingType.PACE, "verified": True},
                {"name": "Haris Rauf", "role": PlayerRole.BOWLER, "team": "Pakistan", "bowling_hand": BattingHand.RIGHT, "bowling_type": BowlingType.PACE, "verified": True},
                {"name": "Naseem Shah", "role": PlayerRole.BOWLER, "team": "Pakistan", "bowling_hand": BattingHand.RIGHT, "bowling_type": BowlingType.PACE, "verified": True},
                {"name": "Shadab Khan", "role": PlayerRole.ALL_ROUNDER, "team": "Pakistan", "bowling_hand": BattingHand.RIGHT, "bowling_type": BowlingType.SPIN, "verified": True},
                {"name": "Mohammad Nawaz", "role": PlayerRole.ALL_ROUNDER, "team": "Pakistan", "bowling_hand": BattingHand.LEFT, "bowling_type": BowlingType.SPIN, "verified": True},
                {"name": "Iftikhar Ahmed", "role": PlayerRole.ALL_ROUNDER, "team": "Pakistan", "batting_hand": BattingHand.RIGHT, "verified": True},
                {"name": "Azam Khan", "role": PlayerRole.WICKET_KEEPER, "team": "Pakistan", "batting_hand": BattingHand.RIGHT, "verified": True},
                {"name": "Saim Ayub", "role": PlayerRole.BATSMAN, "team": "Pakistan", "batting_hand": BattingHand.LEFT, "verified": True},
                {"name": "Usman Khan", "role": PlayerRole.BATSMAN, "team": "Pakistan", "batting_hand": BattingHand.RIGHT, "verified": True},
                {"name": "Abrar Ahmed", "role": PlayerRole.BOWLER, "team": "Pakistan", "bowling_hand": BattingHand.RIGHT, "bowling_type": BowlingType.SPIN, "verified": True},
                {"name": "Abbas Afridi", "role": PlayerRole.BOWLER, "team": "Pakistan", "bowling_hand": BattingHand.RIGHT, "bowling_type": BowlingType.PACE, "verified": True},
                {"name": "Imad Wasim", "role": PlayerRole.ALL_ROUNDER, "team": "Pakistan", "bowling_hand": BattingHand.LEFT, "bowling_type": BowlingType.SPIN, "verified": True}
            ]
        elif format == MatchFormat.ODI:
            return [
                {"name": "Babar Azam", "role": PlayerRole.BATSMAN, "team": "Pakistan", "batting_hand": BattingHand.RIGHT, "verified": True},
                {"name": "Mohammad Rizwan", "role": PlayerRole.WICKET_KEEPER, "team": "Pakistan", "batting_hand": BattingHand.RIGHT, "verified": True},
                {"name": "Fakhar Zaman", "role": PlayerRole.BATSMAN, "team": "Pakistan", "batting_hand": BattingHand.LEFT, "verified": True},
                {"name": "Imam-ul-Haq", "role": PlayerRole.BATSMAN, "team": "Pakistan", "batting_hand": BattingHand.LEFT, "verified": True},
                {"name": "Saud Shakeel", "role": PlayerRole.BATSMAN, "team": "Pakistan", "batting_hand": BattingHand.LEFT, "verified": True},
                {"name": "Shaheen Afridi", "role": PlayerRole.BOWLER, "team": "Pakistan", "bowling_hand": BattingHand.LEFT, "bowling_type": BowlingType.PACE, "verified": True},
                {"name": "Haris Rauf", "role": PlayerRole.BOWLER, "team": "Pakistan", "bowling_hand": BattingHand.RIGHT, "bowling_type": BowlingType.PACE, "verified": True},
                {"name": "Naseem Shah", "role": PlayerRole.BOWLER, "team": "Pakistan", "bowling_hand": BattingHand.RIGHT, "bowling_type": BowlingType.PACE, "verified": True},
                {"name": "Shadab Khan", "role": PlayerRole.ALL_ROUNDER, "team": "Pakistan", "bowling_hand": BattingHand.RIGHT, "bowling_type": BowlingType.SPIN, "verified": True},
                {"name": "Mohammad Nawaz", "role": PlayerRole.ALL_ROUNDER, "team": "Pakistan", "bowling_hand": BattingHand.LEFT, "bowling_type": BowlingType.SPIN, "verified": True},
                {"name": "Iftikhar Ahmed", "role": PlayerRole.ALL_ROUNDER, "team": "Pakistan", "batting_hand": BattingHand.RIGHT, "verified": True},
                {"name": "Salman Ali Agha", "role": PlayerRole.ALL_ROUNDER, "team": "Pakistan", "batting_hand": BattingHand.RIGHT, "verified": True},
                {"name": "Mohammad Wasim Jr", "role": PlayerRole.BOWLER, "team": "Pakistan", "bowling_hand": BattingHand.RIGHT, "bowling_type": BowlingType.PACE, "verified": True},
                {"name": "Usama Mir", "role": PlayerRole.BOWLER, "team": "Pakistan", "bowling_hand": BattingHand.RIGHT, "bowling_type": BowlingType.SPIN, "verified": True},
                {"name": "Saim Ayub", "role": PlayerRole.BATSMAN, "team": "Pakistan", "batting_hand": BattingHand.LEFT, "verified": True}
            ]
        else:  # Test
            return [
                {"name": "Babar Azam", "role": PlayerRole.BATSMAN, "team": "Pakistan", "batting_hand": BattingHand.RIGHT, "verified": True},
                {"name": "Mohammad Rizwan", "role": PlayerRole.WICKET_KEEPER, "team": "Pakistan", "batting_hand": BattingHand.RIGHT, "verified": True},
                {"name": "Abdullah Shafique", "role": PlayerRole.BATSMAN, "team": "Pakistan", "batting_hand": BattingHand.RIGHT, "verified": True},
                {"name": "Imam-ul-Haq", "role": PlayerRole.BATSMAN, "team": "Pakistan", "batting_hand": BattingHand.LEFT, "verified": True},
                {"name": "Saud Shakeel", "role": PlayerRole.BATSMAN, "team": "Pakistan", "batting_hand": BattingHand.LEFT, "verified": True},
                {"name": "Shan Masood", "role": PlayerRole.BATSMAN, "team": "Pakistan", "batting_hand": BattingHand.LEFT, "verified": True},
                {"name": "Shaheen Afridi", "role": PlayerRole.BOWLER, "team": "Pakistan", "bowling_hand": BattingHand.LEFT, "bowling_type": BowlingType.PACE, "verified": True},
                {"name": "Naseem Shah", "role": PlayerRole.BOWLER, "team": "Pakistan", "bowling_hand": BattingHand.RIGHT, "bowling_type": BowlingType.PACE, "verified": True},
                {"name": "Hasan Ali", "role": PlayerRole.BOWLER, "team": "Pakistan", "bowling_hand": BattingHand.RIGHT, "bowling_type": BowlingType.PACE, "verified": True},
                {"name": "Sajid Khan", "role": PlayerRole.BOWLER, "team": "Pakistan", "bowling_hand": BattingHand.RIGHT, "bowling_type": BowlingType.SPIN, "verified": True},
                {"name": "Nauman Ali", "role": PlayerRole.BOWLER, "team": "Pakistan", "bowling_hand": BattingHand.LEFT, "bowling_type": BowlingType.SPIN, "verified": True},
                {"name": "Agha Salman", "role": PlayerRole.ALL_ROUNDER, "team": "Pakistan", "batting_hand": BattingHand.RIGHT, "verified": True},
                {"name": "Mohammad Nawaz", "role": PlayerRole.ALL_ROUNDER, "team": "Pakistan", "bowling_hand": BattingHand.LEFT, "bowling_type": BowlingType.SPIN, "verified": True},
                {"name": "Sarfaraz Ahmed", "role": PlayerRole.WICKET_KEEPER, "team": "Pakistan", "batting_hand": BattingHand.RIGHT, "verified": True},
                {"name": "Faheem Ashraf", "role": PlayerRole.ALL_ROUNDER, "team": "Pakistan", "batting_hand": BattingHand.LEFT, "verified": True}
            ]
    
    def _get_team_squad_data(self, team: str, format: MatchFormat) -> List[Dict]:
        """Predefined team squad data - in production would fetch from API"""
        if team.lower() == "india":
            if format == MatchFormat.T20:
                return [
                    {"name": "Rohit Sharma", "role": PlayerRole.BATSMAN, "team": "India", "batting_hand": BattingHand.RIGHT, "verified": True},
                    {"name": "Virat Kohli", "role": PlayerRole.BATSMAN, "team": "India", "batting_hand": BattingHand.RIGHT, "verified": True},
                    {"name": "KL Rahul", "role": PlayerRole.WICKET_KEEPER, "team": "India", "batting_hand": BattingHand.RIGHT, "verified": True},
                    {"name": "Hardik Pandya", "role": PlayerRole.ALL_ROUNDER, "team": "India", "batting_hand": BattingHand.RIGHT, "verified": True},
                    {"name": "Rishabh Pant", "role": PlayerRole.WICKET_KEEPER, "team": "India", "batting_hand": BattingHand.LEFT, "verified": True},
                    {"name": "Jasprit Bumrah", "role": PlayerRole.BOWLER, "team": "India", "bowling_hand": BattingHand.RIGHT, "bowling_type": BowlingType.PACE, "verified": True},
                    {"name": "Bhuvneshwar Kumar", "role": PlayerRole.BOWLER, "team": "India", "bowling_hand": BattingHand.RIGHT, "bowling_type": BowlingType.PACE, "verified": True},
                    {"name": "Yuzvendra Chahal", "role": PlayerRole.BOWLER, "team": "India", "bowling_hand": BattingHand.RIGHT, "bowling_type": BowlingType.SPIN, "verified": True},
                    {"name": "Ravindra Jadeja", "role": PlayerRole.ALL_ROUNDER, "team": "India", "bowling_hand": BattingHand.LEFT, "bowling_type": BowlingType.SPIN, "verified": True},
                    {"name": "Suryakumar Yadav", "role": PlayerRole.BATSMAN, "team": "India", "batting_hand": BattingHand.RIGHT, "verified": True},
                    {"name": "Ishan Kishan", "role": PlayerRole.WICKET_KEEPER, "team": "India", "batting_hand": BattingHand.LEFT, "verified": True},
                    {"name": "Arshdeep Singh", "role": PlayerRole.BOWLER, "team": "India", "bowling_hand": BattingHand.LEFT, "bowling_type": BowlingType.PACE, "verified": True},
                    {"name": "Mohammed Shami", "role": PlayerRole.BOWLER, "team": "India", "bowling_hand": BattingHand.RIGHT, "bowling_type": BowlingType.PACE, "verified": True},
                    {"name": "Shreyas Iyer", "role": PlayerRole.BATSMAN, "team": "India", "batting_hand": BattingHand.RIGHT, "verified": True},
                    {"name": "Abhishek Sharma", "role": PlayerRole.BATSMAN, "team": "India", "batting_hand": BattingHand.LEFT, "verified": True}
                ]
        elif team.lower() == "australia":
            if format == MatchFormat.T20:
                return [
                    {"name": "Aaron Finch", "role": PlayerRole.BATSMAN, "team": "Australia", "batting_hand": BattingHand.RIGHT, "verified": True},
                    {"name": "David Warner", "role": PlayerRole.BATSMAN, "team": "Australia", "batting_hand": BattingHand.LEFT, "verified": True},
                    {"name": "Steve Smith", "role": PlayerRole.BATSMAN, "team": "Australia", "batting_hand": BattingHand.RIGHT, "verified": True},
                    {"name": "Glenn Maxwell", "role": PlayerRole.ALL_ROUNDER, "team": "Australia", "batting_hand": BattingHand.RIGHT, "verified": True},
                    {"name": "Marcus Stoinis", "role": PlayerRole.ALL_ROUNDER, "team": "Australia", "batting_hand": BattingHand.RIGHT, "verified": True},
                    {"name": "Pat Cummins", "role": PlayerRole.BOWLER, "team": "Australia", "bowling_hand": BattingHand.RIGHT, "bowling_type": BowlingType.PACE, "verified": True},
                    {"name": "Mitchell Starc", "role": PlayerRole.BOWLER, "team": "Australia", "bowling_hand": BattingHand.LEFT, "bowling_type": BowlingType.PACE, "verified": True},
                    {"name": "Josh Hazlewood", "role": PlayerRole.BOWLER, "team": "Australia", "bowling_hand": BattingHand.RIGHT, "bowling_type": BowlingType.PACE, "verified": True},
                    {"name": "Adam Zampa", "role": PlayerRole.BOWLER, "team": "Australia", "bowling_hand": BattingHand.RIGHT, "bowling_type": BowlingType.SPIN, "verified": True},
                    {"name": "Matthew Wade", "role": PlayerRole.WICKET_KEEPER, "team": "Australia", "batting_hand": BattingHand.LEFT, "verified": True},
                    {"name": "Tim David", "role": PlayerRole.BATSMAN, "team": "Australia", "batting_hand": BattingHand.RIGHT, "verified": True},
                    {"name": "Cameron Green", "role": PlayerRole.ALL_ROUNDER, "team": "Australia", "batting_hand": BattingHand.RIGHT, "verified": True},
                    {"name": "Sean Abbott", "role": PlayerRole.BOWLER, "team": "Australia", "bowling_hand": BattingHand.RIGHT, "bowling_type": BowlingType.PACE, "verified": True},
                    {"name": "Josh Inglis", "role": PlayerRole.WICKET_KEEPER, "team": "Australia", "batting_hand": BattingHand.RIGHT, "verified": True},
                    {"name": "Mitchell Marsh", "role": PlayerRole.ALL_ROUNDER, "team": "Australia", "batting_hand": BattingHand.RIGHT, "verified": True}
                ]
        
        # Default empty squad for unknown teams
        return []

# Global instance
cricket_service = CricketDataService()