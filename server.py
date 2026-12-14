"""FastAPI backend for the Sunrise Assistant RAG chatbot.

Run:
    uvicorn server:app --host 127.0.0.1 --port 8000
"""
from contextlib import asynccontextmanager
import json
import time
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

from src import config
from src.chatbot import RAGChatbot
from src.llm import LLMError

WEB_DIR = Path(__file__).resolve().parent / "web"

GREETING_REPLY = (
    "Hi! 👋 I'm the Sunrise college assistant. Ask me about courses, admissions, "
    "fees, hostel, placements or campus facilities. I answer only from the college dataset."
)
GREETING_WORDS = {
    "hi", "hii", "hello", "hey", "good morning", "good afternoon", "good evening"
}


class ChatRequest(BaseModel):
    question: str = Field(..., description="User question (1-500 characters)")
    top_k: Optional[int] = Field(default=None, ge=1, le=8)
    threshold: Optional[float] = Field(default=None, ge=0.0, le=0.95)

    @field_validator("question")
    @classmethod
    def validate_question(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Please enter a non-empty question.")
        if len(cleaned) > 500:
            raise ValueError("Question must be 500 characters or fewer.")
        return cleaned


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load the embedding model and FAISS index once at startup."""
    app.state.bot = RAGChatbot.from_source(config.DATA_PATH)
    yield


app = FastAPI(title="Sunrise Assistant API", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=str(WEB_DIR)), name="static")


def _serialize_sources(hits: List[Any]) -> List[Dict[str, Any]]:
    return [
        {
            "id": h.document.id,
            "score": round(float(h.score), 4),
            "category": h.document.category,
            "question": h.document.question,
            "answer": h.document.answer,
        }
        for h in hits
    ]


def _is_greeting(text: str) -> bool:
    return text.lower().strip(" !.?") in GREETING_WORDS


def _sse(event_type: str, payload: Dict[str, Any]) -> str:
    return f"event: {event_type}\ndata: {json.dumps(payload, ensure_ascii=False)}\n\n"


@app.get("/")
def index() -> FileResponse:
    return FileResponse(WEB_DIR / "index.html")


@app.get("/api/health")
def health(request: Request) -> Dict[str, Any]:
    bot: RAGChatbot = request.app.state.bot
    return {
        "status": "ok",
        "records": bot.report["rows_final"],
        "model": config.GROQ_MODEL,
    }


@app.post("/api/chat")
def chat(body: ChatRequest, request: Request) -> Dict[str, Any]:
    start = time.perf_counter()
    bot: RAGChatbot = request.app.state.bot
    top_k = body.top_k if body.top_k is not None else config.TOP_K
    threshold = body.threshold if body.threshold is not None else config.SIMILARITY_THRESHOLD

    if _is_greeting(body.question):
        return {
            "answer": GREETING_REPLY,
            "grounded": False,
            "sources": [],
            "latency_ms": int((time.perf_counter() - start) * 1000),
        }

    try:
        result = bot.answer(body.question, top_k=top_k, threshold=threshold)
    except LLMError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Unexpected error: {exc}") from exc

    return {
        "answer": result.text,
        "grounded": result.grounded,
        "sources": _serialize_sources(result.sources),
        "latency_ms": int((time.perf_counter() - start) * 1000),
    }


@app.post("/api/chat/stream")
def chat_stream(body: ChatRequest, request: Request) -> StreamingResponse:
    bot: RAGChatbot = request.app.state.bot
    top_k = body.top_k if body.top_k is not None else config.TOP_K
    threshold = body.threshold if body.threshold is not None else config.SIMILARITY_THRESHOLD

    def event_stream() -> Iterator[str]:
        start = time.perf_counter()

        if _is_greeting(body.question):
            yield _sse("sources", {"sources": []})
            yield _sse("token", {"text": GREETING_REPLY})
            yield _sse("done", {"grounded": False, "latency_ms": int((time.perf_counter() - start) * 1000)})
            return

        hits = bot.retriever.retrieve(body.question, top_k, threshold)
        sources = _serialize_sources(hits)
        yield _sse("sources", {"sources": sources})

        if not hits:
            yield _sse("token", {"text": config.FALLBACK_MESSAGE})
            yield _sse("done", {"grounded": False, "latency_ms": int((time.perf_counter() - start) * 1000)})
            return

        full_parts: List[str] = []
        try:
            for chunk in bot.llm.stream(body.question, hits):
                full_parts.append(chunk)
                yield _sse("token", {"text": chunk})
        except LLMError as exc:
            yield _sse("error", {"detail": str(exc)})
            return
        except Exception as exc:
            yield _sse("error", {"detail": f"Unexpected error: {exc}"})
            return

        full_text = "".join(full_parts).strip()
        grounded = bool(full_text) and config.FALLBACK_MESSAGE.lower().rstrip(".") not in full_text.lower()
        yield _sse("done", {"grounded": grounded, "latency_ms": int((time.perf_counter() - start) * 1000)})

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
