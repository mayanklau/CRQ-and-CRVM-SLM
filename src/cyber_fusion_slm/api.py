from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel, Field

from .model import SmallCyberLanguageModel


class AskRequest(BaseModel):
    question: str = Field(..., min_length=3)


class AskResponse(BaseModel):
    intent: str
    answer: str
    top_source: str
    citations: list[str]


class CompleteRequest(BaseModel):
    prompt: str = Field(..., min_length=1)
    max_tokens: int = Field(default=24, ge=1, le=80)


class CompleteResponse(BaseModel):
    completion: str


app = FastAPI(
    title="Cyber Fusion SLM",
    version="0.1.0",
    description="Small local language model combining CRQ and CRVM domain knowledge.",
)
model = SmallCyberLanguageModel()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "cyber-fusion-slm"}


@app.post("/v1/ask", response_model=AskResponse)
def ask(request: AskRequest) -> AskResponse:
    return AskResponse(**model.answer(request.question))


@app.post("/v1/complete", response_model=CompleteResponse)
def complete(request: CompleteRequest) -> CompleteResponse:
    return CompleteResponse(completion=model.complete(request.prompt, max_tokens=request.max_tokens))
