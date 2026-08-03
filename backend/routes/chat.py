from fastapi import APIRouter, Form, HTTPException
from backend.routes.store import PROFILES
from backend.services.ai_provider import generate_completion
from backend.services.guardrails import is_valid_query, handle_guardrail_rejection
from backend.services.prompts import get_self_intro_prompt

router = APIRouter(prefix="/chat", tags=["Chat"])

@router.post("")
async def chat_twin(profile_id: str = Form(...), message: str = Form(...)):
    if profile_id not in PROFILES:
        raise HTTPException(status_code=404, detail="Profile not found.")
    
    # 1. Guardrails check
    if not is_valid_query(message):
        return {"reply": handle_guardrail_rejection()}
        
    profile = PROFILES[profile_id]
    
    # Check if message is asking for self-introduction
    msg_lower = message.lower()
    if any(phrase in msg_lower for phrase in ["introduce", "tell me about yourself", "who are you"]):
        prompt = get_self_intro_prompt("detailed")
    elif "technical intro" in msg_lower:
        prompt = get_self_intro_prompt("technical")
    elif "hr intro" in msg_lower:
        prompt = get_self_intro_prompt("hr")
    elif "elevator pitch" in msg_lower or "short intro" in msg_lower:
        prompt = get_self_intro_prompt("short")
    else:
        prompt = message

    reply = generate_completion(prompt, profile["content"])
    return {"reply": reply}
