import logging
from fastapi import FastAPI, Form
from fastapi.middleware.cors import CORSMiddleware
from backend.routes import upload, chat, interview, resume, career
from backend.services.ai_provider import set_provider_config, get_provider_config

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("persona-ai-main")

app = FastAPI(
    title="PersonaAI - Your AI-Powered Digital Twin Backend",
    description="Backend API powering resume parsers, interview simulator, and digital twin chat routing.",
    version="1.0.0"
)

# Enable CORS for frontend pages
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register route modules
app.include_router(upload.router)
app.include_router(chat.router)
app.include_router(interview.router)
app.include_router(resume.router)
app.include_router(career.router)

@app.post("/settings/configure")
async def configure_settings(provider: str = Form(...), api_key: str = Form(...)):
    """Dynamically set the AI inference model provider and API key."""
    set_provider_config(provider, api_key)
    return {"status": "success", "active_provider": provider}

@app.get("/settings/provider")
async def get_active_provider():
    """Retrieve current provider setting."""
    config = get_provider_config()
    return {
        "provider": config["provider"],
        "has_gemini": bool(config["gemini_api_key"]),
        "has_groq": bool(config["groq_api_key"]),
        "has_openrouter": bool(config["openrouter_api_key"]),
        "has_huggingface": bool(config["hf_api_key"])
    }

@app.get("/")
async def health_check():
    return {"status": "healthy", "service": "PersonaAI Digital Twin API"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=True)
