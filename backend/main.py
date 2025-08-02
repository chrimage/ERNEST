from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Dict, Any, List, Optional
import logging
import os
from pathlib import Path
from contextlib import asynccontextmanager

from orchestrator.simple_orchestrator import SimpleOrchestrator

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global orchestrator instance
orchestrator: Optional[SimpleOrchestrator] = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    global orchestrator
    
    # Startup
    logger.info("Starting ERNEST backend...")
    orchestrator = SimpleOrchestrator()
    await orchestrator.initialize()
    logger.info("ERNEST backend startup complete")
    
    yield
    
    # Shutdown
    logger.info("Shutting down ERNEST backend...")
    if orchestrator:
        await orchestrator.shutdown()
    logger.info("ERNEST backend shutdown complete")

# Create FastAPI app
app = FastAPI(
    title="ERNEST API",
    description="Multi-agent AI Life Operating System",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],  # React dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request/Response models
class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    response: str
    agent: str
    success: bool
    metadata: Optional[Dict[str, Any]] = None
    routing: Optional[Dict[str, Any]] = None
    error: Optional[str] = None

class HistoryResponse(BaseModel):
    conversations: List[Dict[str, Any]]

class StatsResponse(BaseModel):
    memory_stats: Dict[str, Any]
    agent_info: Dict[str, Any]

# API Routes
@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "ERNEST API is running", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "orchestrator_ready": orchestrator is not None}

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """Main chat endpoint"""
    if not orchestrator:
        raise HTTPException(status_code=503, detail="Orchestrator not initialized")
    
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    
    try:
        result = await orchestrator.process_request(request.message)
        return ChatResponse(**result)
    except Exception as e:
        logger.error(f"Error in chat endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/history", response_model=HistoryResponse)  
async def get_conversation_history(limit: int = 20):
    """Get recent conversation history"""
    if not orchestrator:
        raise HTTPException(status_code=503, detail="Orchestrator not initialized")
    
    try:
        conversations = await orchestrator.get_recent_conversations(limit)
        return HistoryResponse(conversations=conversations)
    except Exception as e:
        logger.error(f"Error getting history: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/search")
async def search_conversations(q: str, limit: int = 5):
    """Search conversation history"""
    if not orchestrator:
        raise HTTPException(status_code=503, detail="Orchestrator not initialized")
    
    if not q.strip():
        raise HTTPException(status_code=400, detail="Search query cannot be empty")
    
    try:
        results = await orchestrator.search_conversation_history(q, limit)
        return {"query": q, "results": results}
    except Exception as e:
        logger.error(f"Error searching conversations: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/stats", response_model=StatsResponse)
async def get_system_stats():
    """Get system statistics"""
    if not orchestrator:
        raise HTTPException(status_code=503, detail="Orchestrator not initialized")
    
    try:
        memory_stats = await orchestrator.get_memory_stats()
        agent_info = await orchestrator.get_agent_info()
        return StatsResponse(memory_stats=memory_stats, agent_info=agent_info)
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/clear-session")
async def clear_session():
    """Clear current session memory"""
    if not orchestrator:
        raise HTTPException(status_code=503, detail="Orchestrator not initialized")
    
    try:
        await orchestrator.clear_session_memory()
        return {"message": "Session memory cleared"}
    except Exception as e:
        logger.error(f"Error clearing session: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/preferences")
async def set_preference(key: str, value: str):
    """Set user preference"""  
    if not orchestrator:
        raise HTTPException(status_code=503, detail="Orchestrator not initialized")
    
    try:
        await orchestrator.set_user_preference(key, value)
        return {"message": f"Preference '{key}' set"}
    except Exception as e:
        logger.error(f"Error setting preference: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/preferences/{key}")
async def get_preference(key: str):
    """Get user preference"""
    if not orchestrator:
        raise HTTPException(status_code=503, detail="Orchestrator not initialized")
    
    try:
        value = await orchestrator.get_user_preference(key)
        return {"key": key, "value": value}
    except Exception as e:
        logger.error(f"Error getting preference: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Serve React app in production
frontend_dir = Path(__file__).parent.parent / "frontend" / "dist"
if frontend_dir.exists():
    app.mount("/static", StaticFiles(directory=frontend_dir / "static"), name="static")
    
    @app.get("/{full_path:path}")
    async def serve_frontend(full_path: str):
        """Serve React frontend"""
        if full_path.startswith("api/"):
            raise HTTPException(status_code=404, detail="API endpoint not found")
        
        file_path = frontend_dir / full_path
        if file_path.exists() and file_path.is_file():
            return FileResponse(file_path)
        else:
            return FileResponse(frontend_dir / "index.html")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)