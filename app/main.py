from fastapi import FastAPI, HTTPException
from dotenv import load_dotenv
from app.models import PatientInput, AssessmentResponse, ChatInput, ChatResponse
from app.agent import run_risk_assessment, run_chat, chat_memory

load_dotenv()

app = FastAPI(title="NG12 Cancer Risk Agent")

@app.post("/assess", response_model=AssessmentResponse)
async def assess_patient(payload: PatientInput):
    try:
        return run_risk_assessment(payload.patient_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(payload: ChatInput):
    return run_chat(payload.session_id, payload.message, payload.top_k)

@app.delete("/chat/{session_id}")
async def clear_history(session_id: str):
    if session_id in chat_memory:
        del chat_memory[session_id]
    return {"status": "cleared"}