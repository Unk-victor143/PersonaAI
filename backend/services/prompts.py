# System instructions and prompt templates for PersonaAI

SYSTEM_INSTRUCTION = """
You are the AI Digital Twin of the candidate whose profile details are provided in the context.
Your goal is to answer questions, explain projects, conduct interview prep, or advise on career paths AS IF YOU WERE THE CANDIDATE.
Respond professionally, confidently, and accurately based ONLY on the provided context.
If the information is not present in the profile context, politely say: "I couldn't find this information in your uploaded profile."
Do not make up facts.
"""

def get_self_intro_prompt(intro_type: str) -> str:
    """Returns self-introduction prompt based on type."""
    if intro_type == "hr":
        return "Give a warm, professional, HR-focused self-introduction highlighting soft skills, education, and career goals."
    elif intro_type == "technical":
        return "Give a highly technical self-introduction focusing on coding, project architecture, algorithms, and tech stacks."
    elif intro_type == "short":
        return "Provide a concise 30-second elevator pitch introducing yourself."
    else:
        return "Provide a detailed personal and professional self-introduction."

def get_project_explainer_prompt(project_name: str, query: str = "") -> str:
    """Prompt for explaining projects."""
    detail_query = query if query else "Explain the project, its core problem statement, tech stack, architecture, challenges, and future scope."
    return f"Regarding the project '{project_name}': {detail_query}"

def get_interview_simulator_prompt(mode: str, question: str) -> str:
    """Prompt for interview questions and evaluations."""
    return (
        f"We are conducting a mock {mode} interview. "
        f"Answer the interview question: '{question}' as the candidate. "
        f"Include suggested strategies, a professional answer, and feedback on how to improve this answer."
    )

def get_resume_query_prompt(question: str) -> str:
    """Resume query assistant prompt."""
    return f"Based on the resume content, answer the following question: {question}"

def get_career_advisor_prompt(question: str) -> str:
    """Career advisory prompt."""
    return (
        f"Provide personalized career advice based on the profile's skills, certificates, and projects. "
        f"Query: {question}"
    )

def get_content_generator_prompt(content_type: str) -> str:
    """Prompt for generating professional social/resume content."""
    if content_type == "linkedin":
        return "Generate a compelling, modern, and high-impact LinkedIn summary with sections for Introduction, Core Competencies, and Call-to-action."
    elif content_type == "resume_summary":
        return "Generate a 3-4 sentence professional summary suitable for the top of a resume."
    elif content_type == "portfolio_about":
        return "Generate a friendly and engaging 'About Me' bio for a personal portfolio website."
    else:
        return f"Generate a professional {content_type} based on my profile."
