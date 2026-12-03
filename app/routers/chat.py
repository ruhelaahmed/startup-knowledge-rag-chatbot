# app/routers/chat.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.services.rag import answer_query
import asyncio

router = APIRouter()

class ChatRequest(BaseModel):
    query: str
    k: int = 5
    max_tokens: int = 512

class ChatResponse(BaseModel):
    answer: str

@router.post("/", response_model=ChatResponse)
async def chat(req: ChatRequest):
    if not req.query or not req.query.strip():
        raise HTTPException(status_code=400, detail="Query must be provided.")
    ans = await answer_query(req.query, k=req.k, max_tokens=req.max_tokens)
    return {"answer": ans}
