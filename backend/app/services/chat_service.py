from google import genai
from pydantic import BaseModel
from typing import List, Dict, Any
from app.core.config import settings
from app.core.logging_config import logger

class ChatMessage(BaseModel):
    role: str
    content: str

def generate_chat_reply(job_description: str, chat_history: List[Dict[str, str]], user_message: str) -> str:
    """
    Given the current job's full description, the previous chat history, and the new user message,
    generate a highly contextual response using Google Gemini.
    """
    if not settings.GEMINI_API_KEY:
        logger.error("GEMINI_API_KEY is missing from environment variables.")
        return "I'm sorry, my AI backend is not configured correctly right now. Please add a valid Gemini API key to .env."

    try:
        client = genai.Client(api_key=settings.GEMINI_API_KEY)
        
        # We'll use the speedy flash model for chat interactions
        model_name = "gemini-2.5-flash"
        
        # Build the system context instructions
        system_instruction = (
            "You are an expert AI Career Advisor integrated into a Job Intelligence Platform. "
            "You are currently helping a user review a specific job description. "
            "Always be helpful, concise, and professional. Synthesize information accurately.\n\n"
            "Here is the full text of the job description for context:\n"
            "----------------------------------------\n"
            f"{job_description}\n"
            "----------------------------------------\n\n"
            "Answer the user's questions relying strictly on the job context provided above. "
            "If the answer is not in the job description, say you cannot find it in the description, but you can offer general advice if requested."
        )

        # Build the conversation history in the format google-genai expects.
        # Role must be "user" or "model"
        contents = []
        for msg in chat_history:
            role = "model" if msg["role"] == "assistant" else "user"
            contents.append(
                genai.types.Content(
                    role=role,
                    parts=[genai.types.Part.from_text(text=msg["content"])]
                )
            )

        # Add the new message
        contents.append(
            genai.types.Content(
                role="user",
                parts=[genai.types.Part.from_text(text=user_message)]
            )
        )

        # Call the model
        response = client.models.generate_content(
            model=model_name,
            contents=contents,
            config=genai.types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.3, # Keep it relatively grounded
            ),
        )
        
        return response.text

    except Exception as e:
        logger.error(f"Error communicating with Gemini: {e}")
        return "Sorry, I ran into an issue finding that out for you. Could you try asking in a different way?"
