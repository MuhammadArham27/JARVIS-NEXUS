import logging
import os
from pathlib import Path

import httpx
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

# Allow the existing project configuration filename as well as a standard .env.
# Environment variables supplied by the shell continue to take precedence.
PROJECT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_DIR / "jarvis.env")
load_dotenv(PROJECT_DIR / ".env")

MODE = os.getenv("AI_MODE", "hybrid")
LOCAL_MODEL = os.getenv("LOCAL_MODEL", "qwen2.5:3b")
OLLAMA_URL = os.getenv(
    "OLLAMA_URL", "http://127.0.0.1:11434"
)
CLOUD_MODEL = os.getenv("CLOUD_MODEL", "gpt-5.5")


async def local_response(prompt: str) -> str:
    async with httpx.AsyncClient(timeout=120) as client:
        response = await client.post(
            f"{OLLAMA_URL}/api/generate",
            json={
                "model": LOCAL_MODEL,
                "prompt": prompt,
                "stream": False,
            },
        )
        response.raise_for_status()
        return response.json()["response"]


async def cloud_response(prompt: str) -> str:
    from openai import AsyncOpenAI

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("Cloud API key is not configured.")

    client = AsyncOpenAI(api_key=api_key)
    result = await client.responses.create(
        model=CLOUD_MODEL,
        instructions=(
            "You are JARVIS, a helpful desktop AI assistant. "
            "Be accurate, concise, and transparent about actions."
        ),
        input=prompt,
    )
    return result.output_text


async def generate(prompt: str, prefer_cloud=False) -> str:
    if MODE == "local":
        return await local_response(prompt)

    if MODE == "cloud":
        return await cloud_response(prompt)

    # Hybrid: choose cloud for explicit complex tasks.
    if prefer_cloud and os.getenv("OPENAI_API_KEY"):
        try:
            return await cloud_response(prompt)
        except Exception as boundary_error:
            logger.exception("Cloud model unavailable; falling back to local model (%s)", type(boundary_error).__name__, exc_info=(RuntimeError, RuntimeError("Original exception message redacted."), boundary_error.__traceback__))
            # Local fallback for availability, not for every error.
            return await local_response(prompt)

    return await local_response(prompt)