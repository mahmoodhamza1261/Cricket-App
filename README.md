# PCB Cricket Analysis Platform 🏏

A comprehensive tactical analysis application built for the Pakistan Cricket Board (PCB) to help Pakistani players prepare strategically before each match. The application provides intelligent matchup-specific insights through AI-powered analysis.

## 🌟 Features

### Core Functionality

1. **Format Selection**: Choose between Test, ODI, or T20 cricket formats
2. **Pakistani Player Selection**: Select from current squad or search for players online
3. **Opponent Team & Player Selection**: Choose opponent team and specific players to analyze
4. **Role-Based Matchups**: Enforces bowler vs batsman tactical matchups only
5. **Tactical Chat Assistant**: AI-powered chat for matchup-specific strategic advice

### Key Capabilities

- **Verified Data**: All player data sourced from official ICC/Cricinfo/Cricbuzz sources
- **Dynamic Squad Fetching**: Real-time squad updates for all formats
- **Online Player Search**: Add unlisted players with verified profile fetching
- **Intelligent Matchup Analysis**: Detailed tactical insights based on player profiles
- **Context-Aware Chat**: OpenAI-powered tactical advice with matchup context
- **Professional UI**: Clean, intuitive Streamlit interface

## 🏗️ Architecture

### Backend (FastAPI)
- **API Endpoints**: RESTful APIs for all functionality
- **Data Services**: Cricket data fetching and player profile management
- **Matchup Engine**: Tactical analysis and insight generation
- **Chat Service**: OpenAI integration for intelligent conversations

### Frontend (Streamlit)
- **Step-by-Step Flow**: Guided user experience through 5 clear steps
- **Interactive UI**: Professional interface with real-time feedback
- **Chat Interface**: Seamless tactical conversation experience
- **Responsive Design**: Works across different screen sizes

### Data Sources
- **Primary**: ICC official data, ESPNCricinfo, Cricbuzz
- **Fallback**: Online search with verification
- **AI**: OpenAI GPT-4 for tactical analysis

## 🚀 Quick Start

### Prerequisites
- Python 3.12+
- Docker & Docker Compose (optional)
- OpenAI API Key

### Local Development

1. **Clone and Setup**
   ```bash
   git clone <repository-url>
   cd pcb-cricket-analysis
   ```

2. **Setup Environment**
   ```bash
   # Create virtual environment
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Configure Environment Variables**
   ```bash
   # Copy and edit .env file
   cp .env.example .env
   # Add your OpenAI API key to .env
   ```

4. **Install Dependencies**
   ```bash
   # Backend
   cd backend
   pip install -r requirements.txt

   # Frontend
   cd ../frontend
   pip install -r requirements.txt
   ```

5. **Run Services**
   ```bash
   # Terminal 1: Backend
   cd backend
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

   # Terminal 2: Frontend
   cd frontend
   streamlit run streamlit_app.py --server.port 8501
   ```

6. **Access Application**
   - Frontend: http://localhost:8501
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

### Docker Deployment

1. **Setup Environment**
   ```bash
   # Add your OpenAI API key to .env
   echo "OPENAI_API_KEY=your-api-key-here" >> .env
   ```

2. **Run with Docker Compose**
   ```bash
   docker-compose up --build
   ```

3. **Access Application**
   - Frontend: http://localhost:8501
   - Backend: http://localhost:8000

## 📋 Usage Guide

### Step-by-Step Process

1. **Format Selection**
   - Choose Test, ODI, or T20 format
   - This determines available squads and tactical strategies

2. **Pakistani Player Selection**
   - Select from current Pakistan squad
   - Search online for unlisted players
   - System automatically detects player role (batsman/bowler)

3. **Opponent Team Selection**
   - Choose from 12+ international teams
   - System fetches current squad for selected format

4. **Opponent Player Selection**
   - Role-based filtering (bowlers only see batsmen, vice versa)
   - Validation ensures proper matchups
   - Option to search for unlisted opponents

5. **Tactical Analysis**
   - Detailed matchup summary and insights
   - Interactive chat assistant for tactical questions
   - Sample questions to get started

### Example Scenarios

**Shaheen Afridi vs Abhishek Sharma (T20)**
- System provides bowling strategies against left-hand batsman
- Field placement recommendations
- Delivery type suggestions based on player weaknesses

**Babar Azam vs Jasprit Bumrah (ODI)**
- Batting approach against pace bowling
- Scoring area identification
- Strategy for different match phases

## 🔧 API Documentation

### Core Endpoints

#### Players
- `GET /players/pakistan-squad/{format}` - Get Pakistan squad
- `GET /players/team-squad/{team}/{format}` - Get team squad  
- `POST /players/search` - Search player online
- `GET /players/teams` - Get available teams

#### Matchups
- `POST /matchup/create` - Create new matchup
- `GET /matchup/validate/{pak_role}/{opp_role}` - Validate matchup

#### Chat
- `POST /chat/advice` - Get tactical advice
- `GET /chat/sample-questions/{matchup_id}` - Get sample questions
- `POST /chat/store-matchup/{matchup_id}` - Store matchup context

### Data Models

```python
class PlayerProfile(BaseModel):
    name: str
    role: PlayerRole  # batsman, bowler, all_rounder, wicket_keeper
    team: str
    batting_hand: Optional[BattingHand]  # left, right
    bowling_type: Optional[BowlingType]  # pace, spin, medium_pace
    verified: bool

class MatchupRequest(BaseModel):
    format: MatchFormat  # Test, ODI, T20
    pakistani_player: str
    opponent_team: str
    opponent_player: str
    user_role: PlayerRole
```

## 🔒 Security & Data Privacy

- **No Data Storage**: No personal data permanently stored
- **Verified Sources**: All player data from official cricket sources only
- **API Security**: Rate limiting and error handling
- **Environment Variables**: Sensitive keys properly secured

## 🛠️ Development

### Project Structure
```
pcb-cricket-analysis/
├── backend/
│   ├── app/
│   │   ├── models/         # Pydantic schemas
│   │   ├── routers/        # API endpoints
│   │   ├── services/       # Business logic
│   │   └── main.py         # FastAPI app
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── streamlit_app.py    # Main UI application
│   ├── Dockerfile
│   └── requirements.txt
├── docker-compose.yml
├── .env
└── README.md
```

### Adding New Teams
1. Add team data to `_get_team_squad_data()` in `cricket_service.py`
2. Update team list in `players.py` router
3. Test with different formats

### Adding New Features
1. Update data models in `schemas.py`
2. Add business logic to appropriate service
3. Create API endpoints in routers
4. Update frontend UI components

## 🧪 Testing

### Manual Testing
1. Test all format selections
2. Verify squad fetching for all teams
3. Test player search functionality
4. Validate matchup restrictions
5. Test chat functionality with various questions

### API Testing
```bash
# Test health endpoint
curl http://localhost:8000/health

# Test Pakistan squad
curl http://localhost:8000/players/pakistan-squad/T20

# Test matchup creation
curl -X POST http://localhost:8000/matchup/create \
  -H "Content-Type: application/json" \
  -d '{"format":"T20","pakistani_player":"Shaheen Afridi","opponent_team":"India","opponent_player":"Rohit Sharma","user_role":"bowler"}'
```

## 🚀 Deployment

### Production Considerations
1. **Environment Variables**: Secure OpenAI API key storage
2. **Rate Limiting**: Implement API rate limits
3. **Caching**: Add Redis for squad data caching
4. **Database**: Replace in-memory storage with proper database
5. **Authentication**: Add user authentication for production use
6. **Monitoring**: Add logging and monitoring systems

### Scaling
- Use container orchestration (Kubernetes)
- Implement horizontal scaling for backend services
- Add load balancing for high traffic
- Consider CDN for static assets

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is proprietary to the Pakistan Cricket Board (PCB).

## 🙋 Support

For technical support or questions:
- Check the API documentation at `/docs`
- Review the troubleshooting section
- Contact the development team

---

**Built with ❤️ for Pakistani Cricket** 🇵🇰🏏