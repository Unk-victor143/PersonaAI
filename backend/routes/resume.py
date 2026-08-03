from fastapi import APIRouter, Form, HTTPException
from backend.routes.store import PROFILES
from backend.services.ai_provider import generate_completion
from backend.services.guardrails import is_valid_query, handle_guardrail_rejection
from backend.services.prompts import (
    get_resume_query_prompt,
    get_project_explainer_prompt,
    get_content_generator_prompt
)

router = APIRouter(prefix="/resume", tags=["Resume & Portfolio"])

@router.post("/query")
async def query_resume(profile_id: str = Form(...), question: str = Form(...)):
    """Answer questions from resume context."""
    if profile_id not in PROFILES:
        raise HTTPException(status_code=404, detail="Profile not found.")
    if not is_valid_query(question):
        return {"reply": handle_guardrail_rejection()}
    profile = PROFILES[profile_id]
    prompt = get_resume_query_prompt(question)
    reply = generate_completion(prompt, profile["content"])
    return {"reply": reply}

@router.post("/project-explainer")
async def explain_project(
    profile_id: str = Form(...), 
    project_name: str = Form(...),
    query: str = Form(default="")
):
    """Explain resume projects naturally."""
    if profile_id not in PROFILES:
        raise HTTPException(status_code=404, detail="Profile not found.")
    if query and not is_valid_query(query):
        return {"reply": handle_guardrail_rejection()}
    profile = PROFILES[profile_id]
    prompt = get_project_explainer_prompt(project_name, query)
    reply = generate_completion(prompt, profile["content"])
    return {"reply": reply}

@router.post("/generate-content")
async def generate_content(
    profile_id: str = Form(...), 
    content_type: str = Form(...) # linkedin, resume_summary, portfolio_about
):
    """Generate professional bio summaries."""
    if profile_id not in PROFILES:
        raise HTTPException(status_code=404, detail="Profile not found.")
    profile = PROFILES[profile_id]
    prompt = get_content_generator_prompt(content_type)
    reply = generate_completion(prompt, profile["content"])
    return {"reply": reply}
