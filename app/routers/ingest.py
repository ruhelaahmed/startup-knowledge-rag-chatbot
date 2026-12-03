# app/routers/ingest.py
from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
import pandas as pd
import io
from app.core import qdrant_db
from services.text_splitter import chunk_text
import asyncio
import logging

logger = logging.getLogger("app.routers.ingest")
logger.setLevel(logging.INFO)

router = APIRouter()

def ingest_sync(df: pd.DataFrame):
    texts, metadatas = [], []
    for _, row in df.iterrows():
        content = str(row.get("content", "") or "")
        title = str(row.get("title", "") or "")
        url = str(row.get("url", "") or "")
        chunks = chunk_text(content)
        for c in chunks:
            texts.append(c)
            metadatas.append({"title": title, "url": url})
    if texts:
        qdrant_db.upsert_embeddings(texts, metadatas)
    return len(texts)

@router.post("/csv")
async def ingest_csv(file: UploadFile = File(...), background: BackgroundTasks = None):
    try:
        content = await file.read()
        df = pd.read_csv(io.BytesIO(content))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid CSV: {e}")

    # Run ingestion in thread to avoid blocking event loop
    if background:
        background.add_task(ingest_sync, df)
        return {"status": "accepted", "message": "Ingestion running in background"}
    else:
        count = await asyncio.to_thread(ingest_sync, df)
        return {"status": "ok", "chunks": count}
