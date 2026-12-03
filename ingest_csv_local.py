# ingest_csv_local.py
import pandas as pd
from services.text_splitter import chunk_text
from app.core.qdrant_db import upsert_embeddings
import sys

def main(csv_path="data/scraped_blogs.csv"):
    df = pd.read_csv(csv_path)
    texts, metadatas = [], []
    for _, r in df.iterrows():
        content = str(r.get("content", ""))
        title = str(r.get("title", ""))
        url = str(r.get("url", ""))
        chunks = chunk_text(content)
        for c in chunks:
            texts.append(c)
            metadatas.append({"title": title, "url": url})
    print(f"Uploading {len(texts)} chunks...")
    upsert_embeddings(texts, metadatas)
    print("Done.")

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "data/scraped_blogs.csv"
    main(path)
