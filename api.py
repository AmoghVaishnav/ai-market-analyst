"""
FastAPI application for AI Market Analyst agent.
Works with free/local LLM providers.
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any
import uvicorn

from vector_store import VectorStoreManager
from agent import MarketAnalystAgent
import config

app = FastAPI(
    title="AI Market Analyst API",
    description="API for analyzing market research documents with autonomous routing (Free LLM version)",
    version="1.0.0"
)

# Initialize vector store and agent
print("Initializing AI Market Analyst...")
vector_manager = VectorStoreManager()

try:
    print("Loading existing vector store...")
    vector_manager.vectorstore = vector_manager.load_vector_store()
    print("✓ Vector store loaded")
except Exception as e:
    print(f"Vector store not found. Please run setup.py first.")
    print(f"Error: {e}")
    vector_manager.vectorstore = None

if vector_manager.vectorstore:
    print("Initializing agent...")
    agent = MarketAnalystAgent(vector_manager)
    print(f"✓ Agent initialized with {config.LLM_PROVIDER} provider")
else:
    agent = None


class QueryRequest(BaseModel):
    query: str
    tool: Optional[str] = None


class QueryResponse(BaseModel):
    result: Dict[str, Any]


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "AI Market Analyst API (Free LLM version)",
        "llm_provider": config.LLM_PROVIDER,
        "embedding_model": config.EMBEDDING_MODEL,
        "endpoints": {
            "/query": "POST - Process a query with autonomous routing",
            "/qa": "POST - Perform Q&A",
            "/summarize": "POST - Generate summary",
            "/extract": "POST - Extract structured data",
            "/health": "GET - Health check"
        }
    }


@app.post("/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    """Process query with autonomous routing or specified tool."""
    if agent is None:
        raise HTTPException(status_code=503, detail="Agent not initialized. Run setup.py first.")
    
    try:
        result = agent.process_query(request.query, request.tool)
        return QueryResponse(result=result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/qa")
async def qa_endpoint(request: QueryRequest):
    """Dedicated Q&A endpoint."""
    if agent is None:
        raise HTTPException(status_code=503, detail="Agent not initialized. Run setup.py first.")
    
    try:
        result = agent.perform_qa(request.query)
        return QueryResponse(result=result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/summarize")
async def summarize_endpoint():
    """Dedicated summarization endpoint."""
    if agent is None:
        raise HTTPException(status_code=503, detail="Agent not initialized. Run setup.py first.")
    
    try:
        result = agent.perform_summarization()
        return QueryResponse(result=result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/extract")
async def extract_endpoint():
    """Dedicated extraction endpoint."""
    if agent is None:
        raise HTTPException(status_code=503, detail="Agent not initialized. Run setup.py first.")
    
    try:
        result = agent.perform_extraction()
        return QueryResponse(result=result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    status = {
        "status": "healthy" if agent else "not_ready",
        "llm_provider": config.LLM_PROVIDER,
        "embedding_model": config.EMBEDDING_MODEL,
        "vector_store": "initialized" if vector_manager.vectorstore else "not_initialized",
        "agent": "ready" if agent else "not_ready"
    }
    
    if config.LLM_PROVIDER == "ollama":
        import requests
        try:
            r = requests.get(f"{config.OLLAMA_BASE_URL}/api/tags", timeout=2)
            status["ollama_status"] = "running" if r.ok else "error"
        except:
            status["ollama_status"] = "not_running"
    
    return status


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)