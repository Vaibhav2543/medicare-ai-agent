import sys
import traceback
import os
import io
import uuid
from typing import Dict, Optional
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# File Handling
import PyPDF2
from PIL import Image
import pytesseract

load_dotenv()

from src.agents.orchestrator import MediCareOrchestrator
from src.models.schemas import (
    QueryRequest, AgentResponse, AgentState, MessageRole
)

app = FastAPI(title="MediCare AI Unified System")

# CORS Setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize System
orchestrator = MediCareOrchestrator()
sessions: Dict[str, AgentState] = {}

def get_or_create_session(session_id: Optional[str] = None) -> tuple[str, AgentState]:
    if session_id and session_id in sessions:
        return session_id, sessions[session_id]
    new_id = str(uuid.uuid4())
    sessions[new_id] = AgentState()
    return new_id, sessions[new_id]

def extract_text(file_bytes: bytes, filename: str) -> str:
    """Extracts text from PDF or Images (PNG/JPG)."""
    ext = filename.split('.')[-1].lower()
    try:
        if ext == 'pdf':
            reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
            return "".join([page.extract_text() for page in reader.pages])
        elif ext in ['png', 'jpg', 'jpeg']:
            image = Image.open(io.BytesIO(file_bytes))
            return pytesseract.image_to_string(image)
        else:
            return file_bytes.decode('utf-8')
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error processing {filename}: {str(e)}")

@app.post("/api/upload-record")
async def upload_record(file: UploadFile = File(...), session_id: Optional[str] = Form(None)):
    """Step 1: Upload file to session memory."""
    content = await file.read()
    text = extract_text(content, file.filename)
    
    sid, state = get_or_create_session(session_id)
    state.medical_records.append(text)
    sessions[sid] = state
    
    return {
        "success": True, 
        "session_id": sid, 
        "message": f"File '{file.filename}' added to session. Use session_id '{sid}' to query it."
    }

@app.post("/api/query", response_model=AgentResponse)
async def process_query(request: QueryRequest):
    """Step 2: Unified query endpoint."""
    try:
        session_id, state = get_or_create_session(request.session_id)
        query_lower = request.query.lower()
        
        # Check if user is referencing a file
        report_keywords = ["report", "document", "file", "results", "analysis", "this"]
        is_referencing_file = any(k in query_lower for k in report_keywords)
        
        if is_referencing_file and state.medical_records:
            result_state = orchestrator.analyze_medical_record(
                record_text=state.medical_records[-1], 
                query=request.query,
                session_state=state
            )
        else:
            result_state = orchestrator.process_query(request.query, state)
        
        sessions[session_id] = result_state
        last_msg = next((m for m in reversed(result_state.messages) if m.role == MessageRole.ASSISTANT), None)
        
        return AgentResponse(
            agent_used=result_state.current_agent,
            response=last_msg.content if last_msg else "No response",
            confidence=0.9,
            session_id=session_id
        )
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)