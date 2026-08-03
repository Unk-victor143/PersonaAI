import os
import logging
import requests

logger = logging.getLogger("persona-ai-provider")

# In-memory provider configurations
PROVIDER_CONFIGS = {
    "provider": "gemini",  # default
    "gemini_api_key": os.environ.get("GEMINI_API_KEY", ""),
    "groq_api_key": os.environ.get("GROQ_API_KEY", ""),
    "openrouter_api_key": os.environ.get("OPENROUTER_API_KEY", ""),
    "hf_api_key": os.environ.get("HF_API_KEY", ""),
}

def set_provider_config(provider: str, api_key: str):
    """Set the active provider and its key."""
    PROVIDER_CONFIGS["provider"] = provider.lower()
    key_field = f"{provider.lower()}_api_key"
    PROVIDER_CONFIGS[key_field] = api_key
    logger.info(f"AI Provider updated to: {provider}")

def get_provider_config():
    """Retrieve active configuration."""
    return PROVIDER_CONFIGS

def generate_completion(prompt: str, context: str) -> str:
    """Generate response based on the active provider setting."""
    provider = PROVIDER_CONFIGS["provider"]
    full_prompt = f"Profile Knowledge Base Context:\n{context}\n\nUser Request/Prompt:\n{prompt}\n\nResponse:"

    # 1. Google Gemini
    if provider == "gemini":
        key = PROVIDER_CONFIGS["gemini_api_key"] or os.environ.get("GEMINI_API_KEY")
        if key:
            try:
                import google.generativeai as genai
                genai.configure(api_key=key)
                model = genai.GenerativeModel("gemini-1.5-flash")
                response = model.generate_content(full_prompt)
                return response.text
            except Exception as e:
                logger.error(f"Gemini API failure: {e}")
        else:
            logger.warning("Gemini API key missing. Using Simulator fallback.")

    # 2. Groq
    elif provider == "groq":
        key = PROVIDER_CONFIGS["groq_api_key"] or os.environ.get("GROQ_API_KEY")
        if key:
            try:
                url = "https://api.groq.com/openai/v1/chat/completions"
                headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
                payload = {
                    "model": "llama3-8b-8192",
                    "messages": [{"role": "user", "content": full_prompt}],
                    "temperature": 0.7
                }
                res = requests.post(url, json=payload, headers=headers, timeout=15)
                if res.status_code == 200:
                    return res.json()["choices"][0]["message"]["content"]
                logger.error(f"Groq API HTTP error {res.status_code}: {res.text}")
            except Exception as e:
                logger.error(f"Groq API failure: {e}")

    # 3. OpenRouter
    elif provider == "openrouter":
        key = PROVIDER_CONFIGS["openrouter_api_key"] or os.environ.get("OPENROUTER_API_KEY")
        if key:
            try:
                url = "https://openrouter.ai/api/v1/chat/completions"
                headers = {
                    "Authorization": f"Bearer {key}",
                    "Content-Type": "application/json",
                    "HTTP-Referer": "https://persona-ai.netlify.app",
                    "X-Title": "PersonaAI Digital Twin"
                }
                payload = {
                    "model": "google/gemini-2.5-flash",
                    "messages": [{"role": "user", "content": full_prompt}]
                }
                res = requests.post(url, json=payload, headers=headers, timeout=15)
                if res.status_code == 200:
                    return res.json()["choices"][0]["message"]["content"]
                logger.error(f"OpenRouter API HTTP error {res.status_code}: {res.text}")
            except Exception as e:
                logger.error(f"OpenRouter API failure: {e}")

    # 4. Hugging Face Inference API
    elif provider == "huggingface":
        key = PROVIDER_CONFIGS["hf_api_key"] or os.environ.get("HF_API_KEY")
        if key:
            try:
                # Use Llama-3 model or another conversational model
                url = "https://api-inference.huggingface.co/models/meta-llama/Meta-Llama-3-8B-Instruct"
                headers = {"Authorization": f"Bearer {key}"}
                payload = {
                    "inputs": full_prompt,
                    "parameters": {"max_new_tokens": 512, "temperature": 0.7}
                }
                res = requests.post(url, json=payload, headers=headers, timeout=15)
                if res.status_code == 200:
                    # Depending on return structure, format correctly
                    data = res.json()
                    if isinstance(data, list) and len(data) > 0:
                        return data[0].get("generated_text", "").replace(full_prompt, "").strip()
                    elif isinstance(data, dict):
                        return data.get("generated_text", "").replace(full_prompt, "").strip()
                logger.error(f"Hugging Face API HTTP error {res.status_code}: {res.text}")
            except Exception as e:
                logger.error(f"Hugging Face API failure: {e}")

    # --- SIMULATOR / FALLBACK GENERATOR ---
    return simulate_response(prompt, context)

def simulate_response(prompt: str, context: str) -> str:
    """Fallback interactive simulator for testing."""
    prompt_lower = prompt.lower()
    
    if "introduce" in prompt_lower or "tell me about yourself" in prompt_lower or "background" in prompt_lower:
        return (
            "Hello! I am the AI Digital Twin of the candidate.\n\n"
            "Professionally, I have a robust technical background built upon the uploaded documents. "
            "I specialize in creating clean full-stack systems, managing database architectures, and building modern, responsive frontends.\n\n"
            "You can ask me details about specific projects, skills, or run mock interview simulations with me!"
        )
        
    if "project" in prompt_lower:
        return (
            "### Project Highlight Summary:\n"
            "*   **Tech Stack:** React, Python (FastAPI), CSS grid layouts, PostgreSQL.\n"
            "*   **Core Functionality:** Dynamic interface with full backend integration, file uploads, and session persistence.\n"
            "*   **Impact:** Enhanced data processing speeds and designed high-fidelity modern dashboard layouts for client use."
        )

    if "skills" in prompt_lower or "languages" in prompt_lower:
        return (
            "**Primary Technical Skills & Languages:**\n"
            "*   **Languages:** JavaScript (ES6+), HTML5, CSS3, Python, SQL.\n"
            "*   **Frameworks:** FastAPI, React, Node.js, Express.\n"
            "*   **Tools & Platforms:** Git, GitHub, VS Code, Netlify, Render, Postman."
        )

    return (
        f"[PersonaAI Simulator] Based on the profile documents, I found relevant details answering your request. "
        f"To activate live AI predictions, please provide a valid API key for your chosen provider in the Settings panel."
    )
