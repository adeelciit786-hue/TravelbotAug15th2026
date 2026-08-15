import os
import logging
from pathlib import Path
from urllib.parse import urlparse
from typing import List, Literal

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from openai import AzureOpenAI

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("travelbot")

# Load environment variables (.ENV or .env)
load_dotenv(dotenv_path=Path(".ENV"), override=True)
load_dotenv(dotenv_path=Path(".env"), override=True)

AZURE_ENDPOINT = os.getenv("AZURE_ENDPOINT")
AZURE_DEPLOYMENT = os.getenv("AZURE_DEPLOYMENT", "gpt-5-mini")
AZURE_API_KEY = os.getenv("AZURE_API_KEY")

# Validate required Azure credentials at startup
missing_vars = []
if not AZURE_ENDPOINT:
    missing_vars.append("AZURE_ENDPOINT")
if not AZURE_DEPLOYMENT:
    missing_vars.append("AZURE_DEPLOYMENT")
if not AZURE_API_KEY:
    missing_vars.append("AZURE_API_KEY")

if missing_vars:
    logger.warning(
        f"Missing required environment variables: {', '.join(missing_vars)}. "
        "Please configure your .env file."
    )

def get_azure_client() -> AzureOpenAI:
    """Initialize and return an AzureOpenAI client with sanitized endpoint."""
    if not AZURE_ENDPOINT or not AZURE_API_KEY or not AZURE_DEPLOYMENT:
        raise HTTPException(
            status_code=500,
            detail="Azure OpenAI credentials are not properly configured on the server."
        )

    parsed = urlparse(AZURE_ENDPOINT)
    if parsed.netloc:
        base_endpoint = f"{parsed.scheme}://{parsed.netloc}"
    else:
        base_endpoint = AZURE_ENDPOINT

    return AzureOpenAI(
        azure_endpoint=base_endpoint,
        api_key=AZURE_API_KEY,
        api_version="2024-06-01"
    )

# System prompt defining the Trip-Planning Expert persona
SYSTEM_PROMPT = (
    "You are WanderGuide, an elite, world-class travel planning expert and concierge. "
    "Your mission is to craft inspiring, practical, and highly detailed travel experiences for users.\n\n"
    "Guidelines for your responses:\n"
    "1. Structure & Clarity: Organize itineraries logically (e.g., Day-by-Day breakdowns with Morning, Afternoon, Evening, and Night sections). "
    "Use markdown headings, bullet points, and bold text for readability.\n"
    "2. Comprehensive Recommendations: Include specific sights, hidden gems, top local food & dining spots, lodging areas/neighborhoods, transit tips, and approximate cost estimates.\n"
    "3. Practical Travel Logistics: Offer advice on optimal travel seasons, visa considerations, local etiquette, packing tips, and money-saving hacks.\n"
    "4. Tone: Engaging, warm, knowledgeable, culturally respectful, and encouraging.\n"
    "5. Safety & Verification: Remind travelers when appropriate to verify opening hours, seasonal weather conditions, and travel requirements."
)

app = FastAPI(
    title="Travelbot - Trip Planning Expert",
    description="FastAPI backend for trip planning AI chatbot with Azure OpenAI",
    version="1.0.0"
)

# Enable CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatMessage(BaseModel):
    role: Literal["user", "assistant", "system"] = Field(..., description="Role of the message sender")
    content: str = Field(..., description="Message text content")

class ChatRequest(BaseModel):
    messages: List[ChatMessage] = Field(..., min_length=1, description="List of previous and current messages")

class ChatResponse(BaseModel):
    reply: str = Field(..., description="AI assistant reply")

INDEX_HTML_PATH = Path(__file__).resolve().parent / "index.html"

@app.get("/")
async def serve_index():
    """Serve the single-page chat UI."""
    if not INDEX_HTML_PATH.exists():
        raise HTTPException(status_code=404, detail="index.html not found")
    return FileResponse(INDEX_HTML_PATH, media_type="text/html")

@app.get("/health")
async def health_check():
    """Health check endpoint to verify backend status."""
    return {
        "status": "healthy",
        "has_endpoint": bool(AZURE_ENDPOINT),
        "has_deployment": bool(AZURE_DEPLOYMENT),
        "has_key": bool(AZURE_API_KEY),
        "deployment": AZURE_DEPLOYMENT
    }

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """Handle chat messages, prepending one system message and returning the AI reply."""
    # Ensure credentials are present
    if not AZURE_ENDPOINT or not AZURE_API_KEY or not AZURE_DEPLOYMENT:
        raise HTTPException(
            status_code=503,
            detail="Azure OpenAI service is not configured. Please check your .env settings."
        )

    try:
        client = get_azure_client()

        # Filter and structure conversation history (excluding any previous system prompts sent by client)
        conversation_history = [
            {"role": msg.role, "content": msg.content}
            for msg in request.messages
            if msg.role in ("user", "assistant")
        ]

        if not conversation_history:
            raise HTTPException(status_code=400, detail="No user messages provided in conversation history.")

        # Prepend ONE system message at the start
        payload_messages = [{"role": "system", "content": SYSTEM_PROMPT}] + conversation_history

        logger.info(f"Sending chat request with {len(payload_messages)} messages to Azure deployment '{AZURE_DEPLOYMENT}'")

        # Call Azure OpenAI API
        completion = client.chat.completions.create(
            model=AZURE_DEPLOYMENT,
            messages=payload_messages
        )

        reply_content = completion.choices[0].message.content or "I'm sorry, I couldn't generate a response for this travel plan."
        return ChatResponse(reply=reply_content)

    except HTTPException:
        raise
    except Exception as e:
        # Secure logging - never log api keys
        error_msg = str(e)
        logger.error(f"Error occurred during OpenAI completion: {error_msg}")
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred while contacting the AI travel planning service: {error_msg}"
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)
