from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
import os
from .rag_engine import RAGEngine

app = FastAPI(title="Prism Insight API")

# Initialize RAG Engine
rag = RAGEngine()

# Serve static files
app.mount("/public", StaticFiles(directory="public"), name="public")

class QueryRequest(BaseModel):
    prompt: str
    top_k: int = 3

class DocRequest(BaseModel):
    text: str
    metadata: Optional[dict] = None

@app.on_event("startup")
async def startup_event():
    rag.initialize_index()

@app.get("/")
async def read_index():
    return FileResponse('public/index.html')

@app.post("/api/index/text")
async def index_text(doc: DocRequest):
    try:
        rag.add_documents([{"text": doc.text, "metadata": doc.metadata or {}}])
        return {"status": "success", "message": "Document indexed successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/query")
async def query_rag(request: QueryRequest):
    try:
        result = rag.query(request.prompt, top_k=request.top_k)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/health")
async def health():
    return {"status": "ok", "provider": "Endee Vector Database"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
