import logging
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Dict, Optional

from app.database.database import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.job import Job

from app.services.chat_service import generate_chat_reply
from app.core.config import settings

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/chat", tags=["AI Chat"])

class ChatRequest(BaseModel):
    job_id: str
    message: str
    history: List[Dict[str, str]] = [] # list of {role: str, content: str}

class ChatResponse(BaseModel):
    reply: str
    
@router.post("/ask", response_model=ChatResponse)
async def ask_job_question(request: ChatRequest, db: AsyncSession = Depends(get_db)):
    """
    Ask a question about a specific job description using Google Gemini.
    Requires GEMINI_API_KEY in the environment.
    """
    if not settings.GEMINI_API_KEY:
        raise HTTPException(status_code=500, detail="AI Service is not configured (missing Gemini API Key).")
        
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    # Fetch the job description from the database to use as context
    stmt = select(Job).where(Job.id == request.job_id)
    result = await db.execute(stmt)
    job = result.scalar_one_or_none()

    if not job:
        raise HTTPException(status_code=404, detail="Job not found in database.")

    context_text = job.full_description or job.short_description
    if not context_text:
         return ChatResponse(reply="I am sorry, this job does not have a description to analyze.")

    # Call the chat service
    reply = generate_chat_reply(
        job_description=context_text,
        chat_history=request.history,
        user_message=request.message,
    )
    
    return ChatResponse(reply=reply)
