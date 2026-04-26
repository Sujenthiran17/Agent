import uuid
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from services.pdf_service import extract_text
from services.llm_service import (
    generate_revision_plan,
    generate_flashcards,
    generate_quiz,
    chat_with_notes,
    check_api_key
)

app = FastAPI(title="StudyForge API")

# Allow CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory store for documents
document_store: Dict[str, str] = {}

class PlanRequest(BaseModel):
    document_id: str
    num_days: int = 3
    focus_area: str = ""

class FlashcardsRequest(BaseModel):
    document_id: str
    num_cards: int = 10

class QuizRequest(BaseModel):
    document_id: str
    num_questions: int = 5
    difficulty: str = "Medium"

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    document_id: str
    question: str
    history: List[ChatMessage] = []

@app.get("/api/status")
def status():
    return {"api_ready": check_api_key()}

@app.post("/api/extract")
async def extract_document(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")
    
    file_bytes = await file.read()
    try:
        text = extract_text(file.filename, file_bytes)
        if not text:
            raise HTTPException(status_code=400, detail="Could not extract text from file")
        
        doc_id = str(uuid.uuid4())
        document_store[doc_id] = text
        
        # Word and char count for UI stats
        words = len(text.split())
        chars = len(text)
        
        return {
            "document_id": doc_id,
            "filename": file.filename,
            "words": words,
            "chars": chars
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/plan")
def create_plan(req: PlanRequest):
    if req.document_id not in document_store:
        raise HTTPException(status_code=404, detail="Document not found")
    
    text = document_store[req.document_id]
    try:
        plan = generate_revision_plan(text, req.num_days, req.focus_area)
        return {"plan": plan}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/flashcards")
def create_flashcards(req: FlashcardsRequest):
    if req.document_id not in document_store:
        raise HTTPException(status_code=404, detail="Document not found")
    
    text = document_store[req.document_id]
    try:
        cards = generate_flashcards(text, req.num_cards)
        return {"flashcards": cards}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/quiz")
def create_quiz(req: QuizRequest):
    if req.document_id not in document_store:
        raise HTTPException(status_code=404, detail="Document not found")
    
    text = document_store[req.document_id]
    try:
        quiz = generate_quiz(text, req.num_questions, req.difficulty)
        return {"quiz": quiz}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/chat")
def chat(req: ChatRequest):
    if req.document_id not in document_store:
        raise HTTPException(status_code=404, detail="Document not found")
    
    text = document_store[req.document_id]
    history = [{"role": msg.role, "content": msg.content} for msg in req.history]
    try:
        reply = chat_with_notes(text, req.question, history)
        return {"reply": reply}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
