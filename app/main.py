# app/main.py
from fastapi import FastAPI
from app.routers import ingest, chat, manage, health

app = FastAPI(title="StartupSpells — RAG Chatbot")

app.include_router(health.router, prefix="/health", tags=["Health"])
app.include_router(ingest.router, prefix="/ingest", tags=["Ingest"])
app.include_router(chat.router, prefix="/chat", tags=["Chat"])
app.include_router(manage.router, prefix="/manage", tags=["Manage"])
