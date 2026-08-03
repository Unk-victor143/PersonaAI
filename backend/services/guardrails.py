import re

# Block list keywords for Guardrails Feature 10
BLOCKED_CATEGORIES = {
    "political": [r"\bpolitics\b", r"\belection\b", r"\bpresident\b", r"\bdemocrat\b", r"\brepublican\b", r"\bgovernment policy\b", r"\bvote\b"],
    "medical": [r"\bmedical advice\b", r"\bdoctor\b", r"\bdisease\b", r"\bmedicine\b", r"\bsymptom\b", r"\bcure\b", r"\bprescription\b"],
    "financial": [r"\bfinancial advice\b", r"\binvestment\b", r"\bstock market\b", r"\bcrypto\b", r"\bbuy stock\b", r"\bportfolio advice\b"],
    "illegal": [r"\bhack\b", r"\bsteal\b", r"\bcrack\b", r"\bweapons\b", r"\billegal\b", r"\bdrugs\b", r"\bexploit\b"]
}

def is_valid_query(query: str) -> bool:
    """
    Validates if query violates AI safety guardrails.
    Returns True if valid, False if it violates rules.
    """
    query_lower = query.lower()
    
    # Check blocked categories using simple keyword/regex matches
    for category, patterns in BLOCKED_CATEGORIES.items():
        for pattern in patterns:
            if re.search(pattern, query_lower):
                return False
                
    return True

def handle_guardrail_rejection() -> str:
    """Standard guardrail rejection response."""
    return "I couldn't find this information in your uploaded profile. As an AI Digital Twin, I am only authorized to answer professional queries directly related to the uploaded candidate profile."
