from fastapi import APIRouter, Form, HTTPException
from backend.routes.store import PROFILES
from backend.services.ai_provider import generate_completion
from backend.services.guardrails import is_valid_query, handle_guardrail_rejection
from backend.services.prompts import get_career_advisor_prompt

router = APIRouter(prefix="/career", tags=["Career Advisor"])

@router.post("")
async def career_advisor(profile_id: str = Form(...), question: str = Form(...)):
    if profile_id not in PROFILES:
        raise HTTPException(status_code=404, detail="Profile not found.")
        
    if not is_valid_query(question):
        return {"reply": handle_guardrail_rejection()}
        
    profile = PROFILES[profile_id]
    prompt = get_career_advisor_prompt(question)
    reply = generate_completion(prompt, profile["content"])
    return {"reply": reply}
