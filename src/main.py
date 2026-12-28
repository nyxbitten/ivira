"""
IVIRA - Main Application
FastAPI web server for the AI assistant
"""
import os
import sys
import json
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import List, Dict, Any, Optional

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SRC_DIR)  # project folder: templates/, static/, .env

# Add src to path
sys.path.insert(0, os.path.join(SRC_DIR, 'core'))
sys.path.insert(0, os.path.join(SRC_DIR, 'modules'))

from assistant import IviraAssistant, LMStudioClient
from web_search import WebSearchModule

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

# Pydantic models
class ChatRequest(BaseModel):
    query: str
    max_citations: int = 3

# Global state
conversation_history: List[Dict[str, str]] = []
max_history = 50

# Initialize modules
config = {
    'LM_STUDIO_HOST': os.getenv('LM_STUDIO_HOST', 'localhost'),
    'LM_STUDIO_PORT': os.getenv('LM_STUDIO_PORT', '3000'),
    'QWEN_MODEL_PATH': os.getenv('QWEN_MODEL_PATH', ''),
    'APP_NAME': os.getenv('APP_NAME', 'IVIRA'),
    'DUCKDUCKGO_API_KEY': os.getenv('DUCKDUCKGO_API_KEY', '')
}

assistant = IviraAssistant(config)
web_search = WebSearchModule(config)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan handler for the application"""
    # Startup
    print("IVIRA AI Assistant starting...")
    print(f"LM Studio Host: {config['LM_STUDIO_HOST']}:{config['LM_STUDIO_PORT']}")
    print(f"Model Path: {config['QWEN_MODEL_PATH']}")
    
    lm_status = assistant.lm_client.get_status()
    print(f"LM Studio Status: {lm_status['status']}")
    
    yield
    
    # Shutdown
    print("IVIRA AI Assistant shutting down...")


# Create FastAPI application (after lifespan, so it can be passed in)
app = FastAPI(
    title="IVIRA AI Assistant",
    description="Personal AI assistant with web search capabilities",
    version="0.1.0",
    lifespan=lifespan
)

# Templates and static files
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")


# API Endpoints
@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """Serve the main terminal UI"""
    return templates.TemplateResponse(request, "index.html")


@app.get("/health")
async def health():
    """Used by app.py to check whether the server is running"""
    return {"status": "ok"}


@app.get("/api/status")
async def status():
    """Get assistant status"""
    return assistant.get_status()


@app.post("/api/chat")
def chat(request: ChatRequest):  # plain def: a slow model won't freeze the server
    """Chat with the AI assistant"""
    try:
        lm_status = assistant.lm_client.get_status()
        
        if lm_status['status'] != 'connected':
            raise HTTPException(
                status_code=503,
                detail=f"LM Studio is not connected. Is its server running on port {config['LM_STUDIO_PORT']}?"
            )
        
        response = assistant.chat(request.query)
        
        if not response['success']:
            raise HTTPException(status_code=400, detail=response.get('error', 'Unknown error'))
        
        conversation_history.append({"role": "user", "content": request.query})
        conversation_history.append({"role": "assistant", "content": response['response']})
        del conversation_history[:-max_history]

        return {
            "response": response['response'],
            "citations": response.get('citations', []),
            "success": True
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/search")
def search(query: str):
    """Search the web"""
    result = web_search.search(query)
    
    if not result['success']:
        raise HTTPException(status_code=400, detail=result.get('error', 'Unknown error'))
    
    return {
        "success": True,
        "results": result['results'],
        "citations": result['citations']
    }


@app.get("/api/history")
async def history(limit: int = 10):
    """Get conversation history"""
    return {
        "history": conversation_history[-limit:],
        "total": len(conversation_history)
    }


@app.get("/api/clear")
async def clear_history():
    """Clear conversation history"""
    global conversation_history
    conversation_history = []
    return {"status": "cleared"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True, app_dir=SRC_DIR, reload_dirs=[SRC_DIR])
