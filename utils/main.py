from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from typing import List, Optional

from .llm import generate_response
from .memory import build_prefix, append_exchange, clear_memory


app = FastAPI(title="Vibing Chat-Bot API", version="0.1.0")

# Allow local development from file:// or localhost
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # dev only
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve UI static files at /ui
app.mount("/ui", StaticFiles(directory="ui", html=True), name="ui")


class ChatMessage(BaseModel):
    role: str = Field(..., description="Message role: user|assistant|system")
    content: str = Field(..., description="Message text content")


class ChatRequest(BaseModel):
    messages: List[ChatMessage] = Field(
        default_factory=list,
        description="Conversation messages in order. If empty, `prompt` must be provided.")
    prompt: Optional[str] = Field(
        default=None,
        description="Single-turn prompt if you don't want to pass a full message list.")
    system_prompt: Optional[str] = Field(default=None, description="Optional system instruction")
    model: str = Field(default="gemini-1.5-flash", description="Gemini model name")


class ChatResponse(BaseModel):
    text: str



@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest) -> ChatResponse:
    try:
        # Determine current user prompt (prefer single prompt if provided)
        user_prompt = req.prompt if req.prompt is not None else (
            req.messages[-1].content if req.messages else ""
        )

        # Build memory prefix and compose final prompt
        prefix = build_prefix()
        composed_prompt = f"{prefix}\nuser: {user_prompt}" if prefix else user_prompt

        text = generate_response(
            messages=[],  # handled via prefix composition
            prompt=composed_prompt,
            system_prompt=req.system_prompt,
            model=req.model,
        )

        # Persist exchange to memory
        append_exchange(user_prompt, text)
        return ChatResponse(text=text)
    except Exception as exc:  # noqa: BLE001 - surface error to client in controlled way
        raise HTTPException(status_code=500, detail=str(exc)) from exc


 


@app.post("/memory/reset")
def memory_reset() -> dict:
    clear_memory()
    return {"status": "reset"}


# Run with: uvicorn utils.main:app --reload

