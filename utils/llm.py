from typing import List, Optional, Dict, Any
import os

from google import genai

from config.settings import settings


def _ensure_configured() -> None:
    if not settings.GEMINIAPI:
        raise RuntimeError("GEMINIAPI is not set. Define it in your environment or .env file.")
    # Per google-genai client: read API key from environment variable
    os.environ["GOOGLE_API_KEY"] = settings.GEMINIAPI


def _coerce_prompt(messages: List[Dict[str, Any]], prompt: Optional[str]) -> str:
    if prompt:
        return prompt
    if not messages:
        raise ValueError("Either `prompt` or `messages` must be provided.")
    # For a simple first version, linearize messages into a single prompt string
    parts: List[str] = []
    for m in messages:
        role = m.get("role", "user")
        content = m.get("content", "")
        parts.append(f"{role}: {content}")
    parts.append("assistant:")
    return "\n".join(parts)


def generate_response(
    messages: Optional[List[Dict[str, Any]]] = None,
    prompt: Optional[str] = None,
    system_prompt: Optional[str] = None,
    model: str = "gemini-2.5-flash",
) -> str:
    """Generate a text response using Google's Gemini models.

    Parameters mirror the chat endpoint. `messages` is a list of dicts with keys
    role and content. If `prompt` is provided, it is used directly.
    """
    _ensure_configured()

    # Determine user's input text
    user_input = prompt or _coerce_prompt(messages or [], None)

    # Instantiate client (reads key from GOOGLE_API_KEY)
    client = genai.Client()
    response = client.models.generate_content(model="gemini-2.5-flash", contents=user_input)
    return response.text or ""


