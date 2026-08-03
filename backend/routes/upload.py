import uuid
import logging
from typing import List
from fastapi import APIRouter, UploadFile, File, HTTPException
from backend.routes.store import PROFILES
from backend.services.parser import extract_text

router = APIRouter(prefix="/upload", tags=["Upload"])
logger = logging.getLogger("persona-ai-upload-route")

@router.post("")
async def upload_profile_documents(files: List[UploadFile] = File(...)):
    profile_id = str(uuid.uuid4())
    combined_content = ""
    filenames = []

    for file in files:
        filenames.append(file.filename)
        try:
            content_bytes = await file.read()
            extracted = extract_text(file.filename, content_bytes)
            if extracted:
                combined_content += f"\n--- Document: {file.filename} ---\n{extracted}\n"
        except Exception as e:
            logger.error(f"Error parsing file {file.filename}: {e}")
            combined_content += f"\n--- Document: {file.filename} (Parsing Failed) ---\n"

    if not combined_content.strip():
         raise HTTPException(status_code=400, detail="Could not extract any content from uploaded files.")

    PROFILES[profile_id] = {
        "filenames": filenames,
        "content": combined_content.strip()
    }
    
    logger.info(f"Generated profile {profile_id} with {len(filenames)} files.")
    return {"profile_id": profile_id, "filenames": filenames}
