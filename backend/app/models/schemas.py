from pydantic import BaseModel, Field
from typing import Optional, List, Literal, Dict, Any
from enum import Enum

class MatchFormat(str, Enum):
    TEST = "Test"
    ODI = "ODI"
    T20 = "T20"

class PlayerRole(str, Enum):
    BATSMAN = "batsman"
    BOWLER = "bowler"
    ALL_ROUNDER = "all_rounder"
    WICKET_KEEPER = "wicket_keeper"

class BattingHand(str, Enum):
    LEFT = "left"
    RIGHT = "right"

class BowlingType(str, Enum):
    PACE = "pace"
    SPIN = "spin"
    MEDIUM_PACE = "medium_pace"

class PlayerProfile(BaseModel):
    name: str
    role: PlayerRole
    team: str
    batting_hand: Optional[BattingHand] = None
    bowling_hand: Optional[BattingHand] = None
    bowling_type: Optional[BowlingType] = None
    verified: bool = False
    profile_data: Optional[Dict[str, Any]] = None

class BatsmanProfile(BaseModel):
    strong_zones: List[str] = []
    weak_zones: List[str] = []
    playing_style: str = ""
    dismissal_patterns: List[str] = []
    strike_rate: Optional[float] = None
    average: Optional[float] = None
    preferred_shots: List[str] = []
    weakness_against: List[str] = []

class BowlerProfile(BaseModel):
    strong_deliveries: List[str] = []
    weak_deliveries: List[str] = []
    bowling_average: Optional[float] = None
    economy_rate: Optional[float] = None
    strike_rate: Optional[float] = None
    preferred_lines: List[str] = []
    preferred_lengths: List[str] = []
    variations: List[str] = []

class Squad(BaseModel):
    team: str
    format: MatchFormat
    players: List[PlayerProfile]
    last_updated: str

class MatchupRequest(BaseModel):
    format: MatchFormat
    pakistani_player: str
    opponent_team: str
    opponent_player: str
    user_role: PlayerRole

class MatchupResponse(BaseModel):
    pakistani_player: PlayerProfile
    opponent_player: PlayerProfile
    matchup_insights: Dict[str, Any]
    tactical_summary: str

class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str
    timestamp: Optional[str] = None

class ChatRequest(BaseModel):
    matchup_id: str
    message: str
    context: Optional[Dict[str, Any]] = None

class ChatResponse(BaseModel):
    response: str
    confidence: float
    sources: List[str] = []

class PlayerSearchRequest(BaseModel):
    name: str
    team: str
    format: MatchFormat

class PlayerSearchResponse(BaseModel):
    found: bool
    player: Optional[PlayerProfile] = None
    sources: List[str] = []
    confidence: float