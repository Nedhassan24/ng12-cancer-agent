import os
from dotenv import load_dotenv

load_dotenv() 

if "GOOGLE_API_KEY" not in os.environ:
    load_dotenv("../.env")

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from app.engine import retrieve_context
from app.utils import get_patient_data
from app.models import AssessmentResponse, ChatResponse, Citation

llm = ChatGoogleGenerativeAI(model="gemini-flash-latest", temperature=0)

#PART 1: RISK ASSESSOR 
ASSESSOR_SYSTEM_PROMPT = """
You are an expert Clinical Decision Support Agent specialized in the NICE NG12 Cancer Guidelines.
Your task is to assess a patient's risk based on their structured data and the provided NG12 guidelines.

Patient Data:
{patient_data}

Relevant Guidelines:
{context}

Instructions:
1. Analyze the patient's age, smoking history, and symptoms.
2. Cross-reference with the provided Guidelines chunks.
3. Determine if the patient meets criteria for "Urgent Referral" (usually 2 weeks) or "Urgent Investigation".
4. If no specific criteria are met, state "Routine Referral" or "Monitor".
5. Provide reasoning and cite the specific page numbers.

Output format: JSON with keys "risk_assessment", "reasoning".
"""

def run_risk_assessment(patient_id: str):
    p_data = get_patient_data(patient_id)
    if not p_data:
        raise ValueError("Patient not found")

    symptoms_str = ", ".join(p_data["symptoms"])
    query = f"Referral criteria for {symptoms_str} age {p_data['age']} {p_data['gender']}"
    
    docs = retrieve_context(query)
    context_text = "\n\n".join([f"[Page {d.metadata.get('page', '?')}] {d.page_content}" for d in docs])

    prompt = PromptTemplate.from_template(ASSESSOR_SYSTEM_PROMPT)
    chain = prompt | llm
    
    response = chain.invoke({
        "patient_data": str(p_data),
        "context": context_text
    })

    return AssessmentResponse(
        patient_id=patient_id,
        risk_assessment="See reasoning",
        reasoning=response.content,
        citations=[
            Citation(source="NG12", page=d.metadata.get("page", 0), excerpt=d.page_content[:50]) for d in docs
        ]
    )

#PART 2: CHAT 
chat_memory = {}

CHAT_SYSTEM_PROMPT = """
You are a helpful assistant expert in NICE NG12 Cancer Guidelines.
Answer the user's question using ONLY the provided context. 
If the answer is not in the context, say "I cannot find this in the NG12 guidelines."
Always cite the page number.

History:
{history}

Context:
{context}

Question: {question}
"""

def run_chat(session_id: str, message: str, top_k: int):
    history = chat_memory.get(session_id, [])
    history_str = "\n".join([f"{msg['role']}: {msg['content']}" for msg in history[-5:]])
    
    docs = retrieve_context(message, k=top_k)
    context_text = "\n\n".join([f"Page {d.metadata.get('page', '?')}: {d.page_content}" for d in docs])
    
    prompt = PromptTemplate.from_template(CHAT_SYSTEM_PROMPT)
    chain = prompt | llm
    
    res = chain.invoke({
        "history": history_str,
        "context": context_text,
        "question": message
    })
    
    if session_id not in chat_memory:
        chat_memory[session_id] = []
    chat_memory[session_id].append({"role": "user", "content": message})
    chat_memory[session_id].append({"role": "assistant", "content": res.content})
    
    citations = [
        Citation(
            source="NG12 PDF",
            page=d.metadata.get('page', 0),
            chunk_id=d.metadata.get('chunk_id', 'na'),
            excerpt=d.page_content[:100] + "..."
        ) for d in docs
    ]
    
    return ChatResponse(session_id=session_id, answer=res.content, citations=citations)