from collections.abc import Iterator
import os

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from client import OllamaClient
from service import AIService


app = FastAPI(
    title="Educational AI Assistant API",
    description="FastAPI wrapper around the Ollama client and AI service.",
    version="1.0.0",
)

allowed_origins = [
    origin.strip()
    for origin in os.getenv("ALLOWED_ORIGINS", "*").split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    query: str = Field(..., min_length=1, examples=["Explain photosynthesis"])


class ChatResponse(BaseModel):
    response: str


def get_service() -> AIService:
    return AIService()


def get_client() -> OllamaClient:
    return OllamaClient()


@app.get("/")
def root() -> dict[str, str]:
    return {
        "name": "Educational AI Assistant API",
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health")
def health(client: OllamaClient = Depends(get_client)) -> dict[str, str | bool]:
    is_healthy = client.health_check()

    return {
        "status": "ok" if is_healthy else "unavailable",
        "ollama": is_healthy,
    }


@app.post("/chat", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    service: AIService = Depends(get_service),
) -> ChatResponse:
    try:
        response = "".join(service.ask(request.query))
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"AI service failed: {exc}",
        ) from exc

    return ChatResponse(response=response)


def stream_answer(service: AIService, query: str) -> Iterator[str]:
    try:
        yield from service.ask(query)
    except Exception as exc:
        yield f"Error: {exc}"


@app.post("/chat/stream")
def stream_chat(
    request: ChatRequest,
    service: AIService = Depends(get_service),
) -> StreamingResponse:
    return StreamingResponse(
        stream_answer(service, request.query),
        media_type="text/plain",
    )
