from pydantic import BaseModel
from typing import List, Optional, Any

class PatientInput(BaseModel):
    patient_id: str

class Citation(BaseModel):
    source: str
    page: int
    chunk_id: Optional[str] = None
    excerpt: str

class AssessmentResponse(BaseModel):
    patient_id: str
    risk_assessment: str
    reasoning: str
    citations: List[Citation]

class ChatInput(BaseModel):
    session_id: str
    message: str
    top_k: int = 5

class ChatResponse(BaseModel):
    session_id: str
    answer: str
    citations: List[Citation]