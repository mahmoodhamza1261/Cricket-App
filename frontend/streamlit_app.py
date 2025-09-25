import streamlit as st
import requests
import json
from typing import Dict, List, Optional, Any
import time
import uuid

# Configuration
API_BASE_URL = "http://localhost:8000"

class PCBCricketApp:
    def __init__(self):
        self.api_base = API_BASE_URL
        
    def make_api_request(self, endpoint: str, method: str = "GET", data: Dict = None) -> Dict:
        """Make API request with error handling"""
        try:
            url = f"{self.api_base}/{endpoint.lstrip('/')}"
            
            if method == "GET":
                response = requests.get(url)
            elif method == "POST":
                response = requests.post(url, json=data)
            elif method == "DELETE":
                response = requests.delete(url)
            
            response.raise_for_status()
            return response.json()
        
        except requests.exceptions.RequestException as e:
            error_msg = f"API Error: {str(e)}"
            if hasattr(e, 'response') and e.response is not None:
                try:
                    error_detail = e.response.json()
                    error_msg += f" - {error_detail.get('detail', '')}"
                except:
                    error_msg += f" - Status: {e.response.status_code}"
            st.error(error_msg)
            return {}
    
    def get_pakistan_squad(self, format: str) -> List[Dict]:
        """Get Pakistan squad for format"""
        return self.make_api_request(f"players/pakistan-squad/{format}")
    
    def get_team_squad(self, team: str, format: str) -> List[Dict]:
        """Get team squad for format"""
        return self.make_api_request(f"players/team-squad/{team}/{format}")
    
    def search_player(self, name: str, team: str, format: str) -> Dict:
        """Search for a player online"""
        data = {"name": name, "team": team, "format": format}
        return self.make_api_request("players/search", "POST", data)
    
    def get_available_teams(self) -> List[str]:
        """Get available teams"""
        return self.make_api_request("players/teams")
    
    def create_matchup(self, matchup_data: Dict) -> Dict:
        """Create a new matchup"""
        return self.make_api_request("matchup/create", "POST", matchup_data)
    
    def validate_matchup(self, pakistani_role: str, opponent_role: str) -> Dict:
        """Validate matchup roles"""
        return self.make_api_request(f"matchup/validate/{pakistani_role}/{opponent_role}")
    
    def store_matchup_for_chat(self, matchup_id: str, matchup_data: Dict) -> Dict:
        """Store matchup for chat context"""
        return self.make_api_request(f"chat/store-matchup/{matchup_id}", "POST", matchup_data)
    
    def get_tactical_advice(self, matchup_id: str, message: str) -> Dict:
        """Get tactical advice from chat"""
        data = {"matchup_id": matchup_id, "message": message}
        return self.make_api_request("chat/advice", "POST", data)
    
    def get_sample_questions(self, matchup_id: str) -> List[str]:
        """Get sample questions for matchup"""
        result = self.make_api_request(f"chat/sample-questions/{matchup_id}")
        if isinstance(result, list):
            return result
        else:
            return []  # Return empty list if API call failed

def main():
    st.set_page_config(
        page_title="PCB Cricket Analysis",
        page_icon="🏏",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Initialize app
    app = PCBCricketApp()
    
    # Custom CSS
    st.markdown("""
    <style>
    .main-header {
        background: linear-gradient(90deg, #1e3c72, #2a5298);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
        margin-bottom: 2rem;
    }
    .player-card {
        background: #f8f9fa;
        border: 1px solid #dee2e6;
        border-radius: 8px;
        padding: 1rem;
        margin: 0.5rem 0;
    }
    .player-card-new {
        background: #e8f5e8;
        border: 2px solid #4caf50;
        border-radius: 8px;
        padding: 1rem;
        margin: 0.5rem 0;
        box-shadow: 0 2px 4px rgba(76, 175, 80, 0.2);
    }
    .matchup-summary {
        background: #e3f2fd;
        border-left: 4px solid #1976d2;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 4px;
    }
    .chat-message {
        padding: 0.5rem;
        margin: 0.5rem 0;
        border-radius: 8px;
    }
    .user-message {
        background-color: #e3f2fd;
        border-left: 4px solid #1976d2;
    }
    .assistant-message {
        background-color: #f1f8e9;
        border-left: 4px solid #388e3c;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Main header
    st.markdown("""
    <div class="main-header">
        <h1>🏏 PCB Cricket Analysis Platform</h1>
        <p>Tactical Analysis & Matchup Intelligence for Pakistani Players</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Initialize session state
    if "current_step" not in st.session_state:
        st.session_state.current_step = 1
    if "matchup_data" not in st.session_state:
        st.session_state.matchup_data = {}
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    if "matchup_id" not in st.session_state:
        st.session_state.matchup_id = str(uuid.uuid4())
    if "chat_input_counter" not in st.session_state:
        st.session_state.chat_input_counter = 0
    
    # Sidebar navigation
    st.sidebar.title("🎯 Navigation")
    
    # Step indicator
    steps = [
        "1. Format Selection",
        "2. Pakistani Player",
        "3. Opponent Team",
        "4. Opponent Player", 
        "5. Tactical Analysis"
    ]
    
    for i, step in enumerate(steps, 1):
        if i == st.session_state.current_step:
            st.sidebar.markdown(f"**➤ {step}**")
        elif i < st.session_state.current_step:
            st.sidebar.markdown(f"✅ {step}")
        else:
            st.sidebar.markdown(f"⭕ {step}")
    
    # Reset button
    if st.sidebar.button("🔄 Start Over"):
        st.session_state.current_step = 1
        st.session_state.matchup_data = {}
        st.session_state.chat_history = []
        st.session_state.matchup_id = str(uuid.uuid4())
        st.session_state.chat_input_counter = 0
        st.rerun()
    
    # Main content based on current step
    if st.session_state.current_step == 1:
        show_format_selection(app)
    elif st.session_state.current_step == 2:
        show_pakistani_player_selection(app)
    elif st.session_state.current_step == 3:
        show_opponent_team_selection(app)
    elif st.session_state.current_step == 4:
        show_opponent_player_selection(app)
    elif st.session_state.current_step == 5:
        show_tactical_analysis(app)

def show_format_selection(app: PCBCricketApp):
    """Step 1: Format Selection"""
    st.header("🏏 Step 1: Select Match Format")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🏏 Test Cricket", use_container_width=True, help="5-day format"):
            st.session_state.matchup_data["format"] = "Test"
            # Clear newly added players when format changes
            if "newly_added_players" in st.session_state:
                st.session_state.newly_added_players = []
            if "newly_added_opponents" in st.session_state:
                st.session_state.newly_added_opponents = []
            st.session_state.current_step = 2
            st.rerun()
    
    with col2:
        if st.button("🎯 ODI Cricket", use_container_width=True, help="50-over format"):
            st.session_state.matchup_data["format"] = "ODI"
            # Clear newly added players when format changes
            if "newly_added_players" in st.session_state:
                st.session_state.newly_added_players = []
            if "newly_added_opponents" in st.session_state:
                st.session_state.newly_added_opponents = []
            st.session_state.current_step = 2
            st.rerun()
    
    with col3:
        if st.button("⚡ T20 Cricket", use_container_width=True, help="20-over format"):
            st.session_state.matchup_data["format"] = "T20"
            # Clear newly added players when format changes
            if "newly_added_players" in st.session_state:
                st.session_state.newly_added_players = []
            if "newly_added_opponents" in st.session_state:
                st.session_state.newly_added_opponents = []
            st.session_state.current_step = 2
            st.rerun()
    
    st.info("📋 Select the cricket format you want to analyze for tactical preparation.")

def show_pakistani_player_selection(app: PCBCricketApp):
    """Step 2: Pakistani Player Selection"""
    st.header(f"🇵🇰 Step 2: Select Pakistani Player ({st.session_state.matchup_data['format']})")
    
    # Get Pakistan squad
    pakistan_squad = app.get_pakistan_squad(st.session_state.matchup_data["format"])
    
    if not pakistan_squad:
        st.error("Unable to fetch Pakistan squad. Please try again.")
        return
    
    # Add any newly found players from session state
    if "newly_added_players" not in st.session_state:
        st.session_state.newly_added_players = []
    
    # Combine original squad with newly added players
    all_players = pakistan_squad.copy()
    for new_player in st.session_state.newly_added_players:
        if new_player not in all_players:
            all_players.append(new_player)
    
    # Display squad
    st.subheader("Current Pakistan Squad")
    
    # Filter by role
    role_filter = st.selectbox("Filter by role:", ["All", "batsman", "bowler", "all_rounder", "wicket_keeper"])
    
    if role_filter != "All":
        filtered_squad = [p for p in all_players if p.get("role") == role_filter]
    else:
        filtered_squad = all_players
    
    # Display players
    cols = st.columns(3)
    for i, player in enumerate(filtered_squad):
        col_idx = i % 3
        with cols[col_idx]:
            batting_hand = player.get('batting_hand')
            bowling_type = player.get('bowling_type')
            
            # Check if this is a newly added player
            is_newly_added = player in st.session_state.newly_added_players
            card_class = "player-card-new" if is_newly_added else "player-card"
            new_badge = "🆕 " if is_newly_added else ""
            
            st.markdown(f"""
            <div class="{card_class}">
                <h4>{new_badge}{player['name']}</h4>
                <p><strong>Role:</strong> {player['role'].title() if player.get('role') else 'N/A'}</p>
                <p><strong>Batting:</strong> {batting_hand.title() if batting_hand else 'N/A'}</p>
                <p><strong>Bowling:</strong> {bowling_type.title() if bowling_type else 'N/A'}</p>
                {f'<p><em>🔍 Found via AI Search</em></p>' if is_newly_added else ''}
            </div>
            """, unsafe_allow_html=True)
            
            if st.button(f"Select {player['name']}", key=f"pak_{i}"):
                st.session_state.matchup_data["pakistani_player"] = player['name']
                st.session_state.matchup_data["pakistani_role"] = player['role']
                st.session_state.current_step = 3
                st.rerun()
    
    # Manual player search
    st.subheader("🔍 Player Not Listed?")
    manual_name = st.text_input("Enter player name manually:")
    
    if st.button("Search Online") and manual_name:
        # First check if player is already in current squad
        current_squad_names = [p['name'].lower() for p in all_players]
        
        if manual_name.lower() in current_squad_names:
            st.warning(f"⚠️ {manual_name} is already in the current Pakistani squad! Please select from the list above.")
        else:
            with st.spinner("Searching for player using AI..."):
                result = app.search_player(manual_name, "Pakistan", st.session_state.matchup_data["format"])
                
                if result.get("found"):
                    # Add the found player to the squad
                    new_player = {
                        'name': result["player"]["name"],
                        'role': result["player"]["role"],
                        'batting_hand': result["player"].get("batting_hand"),
                        'bowling_hand': result["player"].get("bowling_hand"),
                        'bowling_type': result["player"].get("bowling_type"),
                        'team': result["player"]["team"],
                        'verified': result["player"]["verified"]
                    }
                    
                    # Add to newly added players list
                    st.session_state.newly_added_players.append(new_player)
                    
                    st.success(f"✅ Found {result['player']['name']}! Added to Current Pakistan Squad. You can now select them from the list above.")
                    st.rerun()
                else:
                    st.error("Player not found or not verified as a Pakistani cricket player. Please check the spelling or try a different name.")

def show_opponent_team_selection(app: PCBCricketApp):
    """Step 3: Opponent Team Selection"""
    st.header("🌍 Step 3: Select Opponent Team")
    
    # Get available teams
    teams = app.get_available_teams()
    
    if not teams:
        st.error("Unable to fetch team list. Please try again.")
        return
    
    # Display teams in grid
    cols = st.columns(4)
    for i, team in enumerate(teams):
        col_idx = i % 4
        with cols[col_idx]:
            if st.button(f"🏏 {team}", key=f"team_{i}", use_container_width=True):
                st.session_state.matchup_data["opponent_team"] = team
                # Clear newly added opponents when team changes
                if "newly_added_opponents" in st.session_state:
                    st.session_state.newly_added_opponents = []
                st.session_state.current_step = 4
                st.rerun()
    
    st.info("🎯 Select the opponent team you'll be facing in the match.")

def show_opponent_player_selection(app: PCBCricketApp):
    """Step 4: Opponent Player Selection"""
    st.header(f"🎯 Step 4: Select Opponent Player ({st.session_state.matchup_data['opponent_team']})")
    
    # Get opponent squad
    opponent_squad = app.get_team_squad(
        st.session_state.matchup_data["opponent_team"],
        st.session_state.matchup_data["format"]
    )
    
    if not opponent_squad:
        st.error("Unable to fetch opponent squad. Please try again.")
        return
    
    # Add any newly found opponent players from session state
    if "newly_added_opponents" not in st.session_state:
        st.session_state.newly_added_opponents = []
    
    # Combine original squad with newly added opponents
    all_opponents = opponent_squad.copy()
    for new_opponent in st.session_state.newly_added_opponents:
        if new_opponent not in all_opponents:
            all_opponents.append(new_opponent)
    
    # Role-based filtering
    pakistani_role = st.session_state.matchup_data["pakistani_role"]
    
    st.info(f"🎯 As a {pakistani_role}, you can only select opponents you'll face directly:")
    
    # Filter based on Pakistani player's role
    if pakistani_role in ["bowler", "all_rounder"]:
        st.info("🎳 **Bowlers** can only analyze **batsmen** and **wicket-keepers**")
        allowed_roles = ["batsman", "wicket_keeper", "all_rounder"]
    else:  # batsman, wicket_keeper
        st.info("🏏 **Batsmen** can only analyze **bowlers**")
        allowed_roles = ["bowler", "all_rounder"]
    
    # Filter opponents
    filtered_opponents = [p for p in all_opponents if p.get("role") in allowed_roles]
    
    if not filtered_opponents:
        st.warning("No suitable opponents found for this matchup.")
        return
    
    # Display opponents
    cols = st.columns(3)
    for i, player in enumerate(filtered_opponents):
        col_idx = i % 3
        with cols[col_idx]:
            # Validate matchup
            validation = app.validate_matchup(pakistani_role, player['role'])
            
            if validation.get("valid"):
                batting_hand = player.get('batting_hand')
                bowling_type = player.get('bowling_type')
                role = player.get('role')
                
                # Check if this is a newly added opponent
                is_newly_added = player in st.session_state.newly_added_opponents
                card_class = "player-card-new" if is_newly_added else "player-card"
                new_badge = "🆕 " if is_newly_added else ""
                
                st.markdown(f"""
                <div class="{card_class}">
                    <h4>{new_badge}{player['name']}</h4>
                    <p><strong>Role:</strong> {role.title() if role else 'N/A'}</p>
                    <p><strong>Team:</strong> {player['team']}</p>
                    <p><strong>Batting:</strong> {batting_hand.title() if batting_hand else 'N/A'}</p>
                    <p><strong>Bowling:</strong> {bowling_type.title() if bowling_type else 'N/A'}</p>
                    <p style="color: green;"><strong>✅ Valid Matchup</strong></p>
                    {f'<p><em>🔍 Found via AI Search</em></p>' if is_newly_added else ''}
                </div>
                """, unsafe_allow_html=True)
                
                if st.button(f"Analyze vs {player['name']}", key=f"opp_{i}"):
                    st.session_state.matchup_data["opponent_player"] = player['name']
                    st.session_state.matchup_data["opponent_role"] = player['role']
                    st.session_state.current_step = 5
                    st.rerun()
    
    # Manual opponent search
    st.subheader("🔍 Opponent Not Listed?")
    manual_opponent = st.text_input("Enter opponent name manually:")
    
    if st.button("Search Opponent Online") and manual_opponent:
        # First check if opponent is already in current squad
        current_opponent_names = [p['name'].lower() for p in all_opponents]
        
        if manual_opponent.lower() in current_opponent_names:
            st.warning(f"⚠️ {manual_opponent} is already in the current {st.session_state.matchup_data['opponent_team']} squad! Please select from the list above.")
        else:
            with st.spinner("Searching for opponent using AI..."):
                result = app.search_player(
                    manual_opponent, 
                    st.session_state.matchup_data["opponent_team"], 
                    st.session_state.matchup_data["format"]
                )
                
                if result.get("found"):
                    # Validate the matchup
                    opponent_role = result["player"]["role"]
                    validation = app.validate_matchup(pakistani_role, opponent_role)
                    
                    if validation.get("valid"):
                        # Add the found opponent to the squad
                        new_opponent = {
                            'name': result["player"]["name"],
                            'role': result["player"]["role"],
                            'batting_hand': result["player"].get("batting_hand"),
                            'bowling_hand': result["player"].get("bowling_hand"),
                            'bowling_type': result["player"].get("bowling_type"),
                            'team': result["player"]["team"],
                            'verified': result["player"]["verified"]
                        }
                        
                        # Add to newly added opponents list
                        st.session_state.newly_added_opponents.append(new_opponent)
                        
                        st.success(f"✅ Found {result['player']['name']}! Valid matchup confirmed. Added to {st.session_state.matchup_data['opponent_team']} squad. You can now select them from the list above.")
                        st.rerun()
                    else:
                        st.error(f"❌ Player found but invalid matchup: {validation.get('reason', 'Roles are not compatible for direct analysis')}")
                else:
                    st.error("Opponent not found or not verified as a cricket player from this team. Please check the spelling or try a different name.")

def show_tactical_analysis(app: PCBCricketApp):
    """Step 5: Tactical Analysis & Chat"""
    st.header("🎯 Step 5: Tactical Analysis & Chat Assistant")
    
    # Create matchup if not already done
    if "matchup_created" not in st.session_state:
        with st.spinner("Creating tactical matchup analysis..."):
            matchup_request = {
                "format": st.session_state.matchup_data["format"],
                "pakistani_player": st.session_state.matchup_data["pakistani_player"],
                "opponent_team": st.session_state.matchup_data["opponent_team"],
                "opponent_player": st.session_state.matchup_data["opponent_player"],
                "user_role": st.session_state.matchup_data["pakistani_role"]
            }
            
            matchup_result = app.create_matchup(matchup_request)
            
            if matchup_result:
                st.session_state.matchup_result = matchup_result
                
                # Store matchup for chat context
                store_result = app.store_matchup_for_chat(st.session_state.matchup_id, matchup_result)
                if store_result.get("status") == "success":
                    st.session_state.matchup_created = True
                else:
                    st.error("Failed to store matchup for chat context. Sample questions may not work.")
    
    if "matchup_result" in st.session_state:
        matchup = st.session_state.matchup_result
        
        # Display matchup summary
        st.markdown(f"""
        <div class="matchup-summary">
            <h3>📊 Matchup Summary</h3>
            <p><strong>Format:</strong> {st.session_state.matchup_data['format']}</p>
            <p><strong>Pakistani Player:</strong> {matchup['pakistani_player']['name']} ({matchup['pakistani_player']['role'].title()})</p>
            <p><strong>Opponent:</strong> {matchup['opponent_player']['name']} ({matchup['opponent_player']['role'].title()}, {matchup['opponent_player']['team']})</p>
            <p><strong>Matchup Type:</strong> {matchup['matchup_insights'].get('matchup_type', '').replace('_', ' ').title()}</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Tactical summary
        st.subheader("📋 Tactical Summary")
        st.markdown(matchup['tactical_summary'])
        
        # Chat interface
        st.subheader("💬 Tactical Chat Assistant")
        
        # Get sample questions
        sample_questions = []
        try:
            sample_questions = app.get_sample_questions(st.session_state.matchup_id)
        except Exception as e:
            st.warning(f"Could not load sample questions: {str(e)}")
        
        if sample_questions:
            st.subheader("💡 Sample Questions")
            cols = st.columns(2)
            for i, question in enumerate(sample_questions[:6]):  # Show max 6 questions
                col_idx = i % 2
                with cols[col_idx]:
                    if st.button(question, key=f"sample_{i}"):
                        # Set the question as the current input and increment counter
                        st.session_state.current_question = question
                        st.session_state.chat_input_counter += 1
                        st.rerun()
        
        # Chat history display
        if st.session_state.chat_history:
            st.subheader("🗨️ Conversation")
            for i, message in enumerate(st.session_state.chat_history):
                if message['role'] == 'user':
                    st.markdown(f"""
                    <div class="chat-message user-message">
                        <strong>You:</strong> {message['content']}
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div class="chat-message assistant-message">
                        <strong>Tactical Assistant:</strong> {message['content']}
                    </div>
                    """, unsafe_allow_html=True)
        
        # Chat input
        input_value = st.session_state.get("current_question", "")
        user_input = st.text_input(
            "Ask your tactical question:", 
            value=input_value,
            key=f"chat_input_{st.session_state.chat_input_counter}",
            placeholder="e.g., What field should I set in the powerplay?"
        )
        
        # Clear the current question after it's been set
        if "current_question" in st.session_state:
            del st.session_state.current_question
        
        col1, col2 = st.columns([1, 4])
        with col1:
            send_button = st.button("Send 📤")
        with col2:
            if st.button("Clear Chat 🗑️"):
                st.session_state.chat_history = []
                app.make_api_request(f"chat/clear-conversation/{st.session_state.matchup_id}", "DELETE")
                st.rerun()
        
        if send_button and user_input:
            with st.spinner("Getting tactical advice..."):
                # Add user message to history
                st.session_state.chat_history.append({
                    "role": "user",
                    "content": user_input
                })
                
                # Get AI response
                response = app.get_tactical_advice(st.session_state.matchup_id, user_input)
                
                if response and response.get("response"):
                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": response["response"]
                    })
                else:
                    st.session_state.chat_history.append({
                        "role": "assistant", 
                        "content": "I'm sorry, I couldn't process your question. Please try again."
                    })
                
                # Increment counter to clear input field
                st.session_state.chat_input_counter += 1
                st.rerun()

if __name__ == "__main__":
    main()