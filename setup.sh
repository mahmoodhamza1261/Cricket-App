#!/bin/bash
# Setup script for PCB Cricket Analysis Platform

echo "🏏 PCB Cricket Analysis Platform Setup"
echo "======================================"

# Check Python version
echo "Checking Python version..."
python3 --version

# Create virtual environment if it doesn't exist
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source .venv/bin/activate

# Install backend dependencies
echo "Installing backend dependencies..."
cd backend
pip install -r requirements.txt
cd ..

# Install frontend dependencies
echo "Installing frontend dependencies..."
cd frontend
pip install -r requirements.txt
cd ..

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env file..."
    cat > .env << EOF
# OpenAI API Configuration
OPENAI_API_KEY=your-openai-api-key-here

# Cricket API Configuration (for future use)
CRICINFO_API_KEY=your-cricinfo-api-key
CRICBUZZ_API_KEY=your-cricbuzz-api-key

# Application Settings
DEBUG=True
LOG_LEVEL=INFO
EOF
    echo "⚠️  Please edit .env file and add your OpenAI API key"
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env file and add your OpenAI API key"
echo "2. Run backend: cd backend && uvicorn app.main:app --reload"
echo "3. Run frontend: cd frontend && streamlit run streamlit_app.py"
echo "4. Or use Docker: docker-compose up --build"
echo ""
echo "Access the application:"
echo "- Frontend: http://localhost:8501"
echo "- Backend API: http://localhost:8000"
echo "- API Docs: http://localhost:8000/docs"