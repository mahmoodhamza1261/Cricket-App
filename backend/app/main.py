from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import routers
from .routers import players, matchup, chat, squads

# Create FastAPI app
app = FastAPI(
    title="PCB Cricket Analysis API",
    description="API for Pakistan Cricket Board tactical analysis application",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(players.router)
app.include_router(matchup.router)
app.include_router(chat.router)
app.include_router(squads.router)

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "PCB Cricket Analysis API",
        "version": "1.0.0",
        "status": "active",
        "endpoints": {
            "players": "/players/",
            "matchup": "/matchup/", 
            "chat": "/chat/",
            "squads": "/squads/",
            "docs": "/docs",
            "redoc": "/redoc"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "PCB Cricket Analysis API",
        "timestamp": "2025-09-25"
    }

@app.exception_handler(404)
async def not_found_handler(request, exc):
    """Custom 404 handler"""
    return JSONResponse(
        status_code=404,
        content={"message": "Endpoint not found", "path": str(request.url.path)}
    )

@app.exception_handler(500)
async def internal_error_handler(request, exc):
    """Custom 500 handler"""
    return JSONResponse(
        status_code=500,
        content={"message": "Internal server error", "detail": str(exc)}
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app", 
        host="0.0.0.0", 
        port=8000, 
        reload=True
    )