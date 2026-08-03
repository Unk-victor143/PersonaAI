from fastapi import APIRouter, Form, HTTPException
from backend.routes.store import PROFILES
from backend.services.ai_provider import generate_completion
from backend.services.guardrails import is_valid_query, handle_guardrail_rejection
from backend.services.prompts import get_interview_simulator_prompt

router = APIRouter(prefix="/interview", tags=["Interview"])

@router.post("")
async def interview_prep(
    profile_id: str = Form(...), 
    mode: str = Form(...), # hr, technical, project
    question: str = Form(...)
):
    if profile_id not in PROFILES:
        raise HTTPException(status_code=404, detail="Profile not found.")
        
    if not is_valid_query(question):
        return {"reply": handle_guardrail_rejection()}
        
    profile = PROFILES[profile_id]
    prompt = get_interview_simulator_prompt(mode, question)
    reply = generate_completion(prompt, profile["content"])
    return {"reply": reply}
