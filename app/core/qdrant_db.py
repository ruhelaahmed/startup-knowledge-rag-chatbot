# app/core/qdrant_db.py
import os
import logging
import json
from typing import List, Dict, Any, Optional

import requests
from dotenv import load_dotenv

from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams
from qdrant_client.http.models import CollectionInfo

from langchain_qdrant import QdrantVectorStore
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings

logger = logging.getLogger("app.core.qdrant_db")
logger.setLevel(logging.INFO)
if not logger.handlers:
    h = logging.StreamHandler()
    h.setFormatter(logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s"))
    logger.addHandler(h)

load_dotenv()

_QDRANT_URL = "https://dd9f9884-52e0-4359-9ad4-13150341af94.us-west-1-0.aws.cloud.qdrant.io:6333"
_QDRANT_API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhY2Nlc3MiOiJtIn0.7_7WNIupHEffpvGyLj9IEkO6ImKWwsvD80I7PbQfDqM"
_COLLECTION_NAME = os.getenv("COLLECTION_NAME", "startupspells_blogs")
_EMBEDDING_MODEL_NAME = os.getenv("HF_EMBEDDING_MODEL_NAME", "all-MiniLM-L6-v2")

# Optional cloud management
_QDRANT_CLOUD_BASE = os.getenv("QDRANT_CLOUD_BASE")
_QDRANT_ACCOUNT_ID = os.getenv("QDRANT_ACCOUNT_ID")
_QDRANT_MANAGEMENT_API_KEY = os.getenv("QDRANT_MANAGEMENT_API_KEY")

# Validate
if not _QDRANT_URL:
    raise ValueError("QDRANT_URL is required in env.")
if not _QDRANT_API_KEY:
    raise ValueError("QDRANT_API_KEY is required in env.")
if not _EMBEDDING_MODEL_NAME:
    raise ValueError("HF_EMBEDDING_MODEL_NAME is required in env.")

# Embeddings (global)
try:
    embedding_model = HuggingFaceEmbeddings(model_name=_EMBEDDING_MODEL_NAME)
    _EMBEDDING_DIMENSION = len(embedding_model.embed_query("test"))
    logger.info("Loaded embedding model %s (dim=%s)", _EMBEDDING_MODEL_NAME, _EMBEDDING_DIMENSION)
except Exception as e:
    logger.critical("Failed to initialize embedding model: %s", e, exc_info=True)
    raise

# Qdrant client init
try:
    qdrant_client = QdrantClient(url=_QDRANT_URL, api_key=_QDRANT_API_KEY, timeout=180)
    _ = qdrant_client.get_collections()
    logger.info("Connected to Qdrant data endpoint.")
except Exception as e:
    logger.critical("Failed to connect to Qdrant: %s", e, exc_info=True)
    raise

# Ensure collection exists (robust)
def ensure_collection(collection_name: str, vector_size: int, distance_metric: Distance = Distance.COSINE) -> None:
    try:
        collections = [c.name for c in qdrant_client.get_collections().collections]
        if collection_name not in collections:
            logger.info("Creating collection %s (size=%s)", collection_name, vector_size)
            qdrant_client.create_collection(
                collection_name=collection_name,
                vectors_config=VectorParams(size=vector_size, distance=distance_metric)
            )
            logger.info("Collection %s created", collection_name)
            return

        logger.info("Collection %s exists, verifying config...", collection_name)
        collection_info: CollectionInfo = qdrant_client.get_collection(collection_name=collection_name)

        actual_size = None
        actual_distance = None
        try:
            cfg = collection_info.config
            if getattr(cfg, "params", None) and getattr(cfg.params, "vectors", None) is not None:
                vectors_cfg = cfg.params.vectors
                if isinstance(vectors_cfg, dict):
                    first = next(iter(vectors_cfg.values()))
                    actual_size = getattr(first, "size", None)
                    actual_distance = getattr(first, "distance", None)
                else:
                    actual_size = getattr(vectors_cfg, "size", None)
                    actual_distance = getattr(vectors_cfg, "distance", None)
        except Exception:
            logger.warning("Could not parse collection config structure; skipping deep verification.")

        if actual_size is None:
            logger.warning("Unable to determine existing vector size for collection %s. Consider verifying manually.", collection_name)
        else:
            if actual_size != vector_size:
                logger.warning("Collection %s vector size mismatch: expected %s but got %s", collection_name, vector_size, actual_size)
            else:
                logger.info("Collection %s vector size matches expected %s", collection_name, vector_size)

    except Exception as e:
        logger.critical("Error ensuring collection: %s", e, exc_info=True)
        raise

ensure_collection(_COLLECTION_NAME, _EMBEDDING_DIMENSION, Distance.COSINE)

# Vector store (LangChain wrapper)
try:
    vector_store = QdrantVectorStore(client=qdrant_client, collection_name=_COLLECTION_NAME, embedding=embedding_model)
    logger.info("QdrantVectorStore initialized for collection %s", _COLLECTION_NAME)
except Exception as e:
    logger.critical("Failed to initialize QdrantVectorStore: %s", e, exc_info=True)
    raise

# Public functions

def upsert_embeddings(texts: List[str], metadatas: List[Dict[str, Any]]) -> None:
    """Upsert text chunks; vector_store will use embedding_model to embed."""
    if not texts:
        logger.info("No texts provided to upsert.")
        return
    if len(metadatas) != len(texts):
        logger.warning("metadatas length mismatch; generating placeholders.")
        metadatas = [{"source": "unknown"} for _ in texts]

    docs = [Document(page_content=t, metadata=m) for t, m in zip(texts, metadatas)]
    try:
        logger.info("Adding %d documents to collection %s", len(docs), _COLLECTION_NAME)
        vector_store.add_documents(docs)
        logger.info("Documents upserted.")
    except Exception as e:
        logger.error("Failed to upsert documents: %s", e, exc_info=True)
        raise

def get_vector_retriever(k: int = 5):
    logger.info("Creating retriever with k=%d", k)
    return vector_store.as_retriever(search_type="mmr", search_kwargs={"k": k})

def delete_collection(collection_name: str = _COLLECTION_NAME) -> None:
    try:
        logger.warning("Deleting collection %s ...", collection_name)
        qdrant_client.delete_collection(collection_name=collection_name)
        logger.info("Deleted collection %s", collection_name)
    except Exception as e:
        logger.error("delete_collection failed: %s", e, exc_info=True)
        raise

def list_collections() -> List[str]:
    try:
        return [c.name for c in qdrant_client.get_collections().collections]
    except Exception as e:
        logger.error("list_collections failed: %s", e, exc_info=True)
        return []

def get_collection_info(collection_name: str = _COLLECTION_NAME) -> Optional[Dict[str, Any]]:
    try:
        info = qdrant_client.get_collection(collection_name=collection_name)
        return json.loads(info.json()) if hasattr(info, "json") else info
    except Exception as e:
        logger.error("get_collection_info failed: %s", e, exc_info=True)
        return None

def delete_points_by_ids(ids: List[int], collection_name: str = _COLLECTION_NAME) -> None:
    try:
        qdrant_client.delete(collection_name=collection_name, points_selector={"points": ids})
        logger.info("Deleted %d points from %s", len(ids), collection_name)
    except Exception as e:
        logger.error("delete_points_by_ids failed: %s", e, exc_info=True)
        raise

def set_payload(point_id: int, payload: Dict[str, Any], collection_name: str = _COLLECTION_NAME) -> None:
    try:
        qdrant_client.set_payload(collection_name=collection_name, payload=payload, points=[point_id])
        logger.info("Set payload for point %s", point_id)
    except Exception as e:
        logger.error("set_payload failed: %s", e, exc_info=True)
        raise

def count_points(collection_name: str = _COLLECTION_NAME) -> int:
    try:
        info = qdrant_client.get_collection(collection_name=collection_name)
        # Attempt multiple ways to read count safely
        if hasattr(info, "points_count"):
            return int(info.points_count or 0)
        if getattr(info, "shards", None):
            return int(info.shards[0].vector_count or 0)
        return 0
    except Exception as e:
        logger.error("count_points failed: %s", e, exc_info=True)
        return 0

# --- Cloud / cluster management via Qdrant Cloud REST API (optional) ---

def _cloud_headers():
    if not _QDRANT_MANAGEMENT_API_KEY:
        return {}
    return {"Authorization": f"apikey {_QDRANT_MANAGEMENT_API_KEY}", "Content-Type": "application/json"}

def list_clusters() -> List[Dict[str, Any]]:
    if not _QDRANT_CLOUD_BASE or not _QDRANT_ACCOUNT_ID:
        logger.warning("Cloud management variables not configured; cannot list clusters.")
        return []
    url = f"{_QDRANT_CLOUD_BASE}/accounts/{_QDRANT_ACCOUNT_ID}/clusters"
    try:
        r = requests.get(url, headers=_cloud_headers(), timeout=30)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        logger.error("list_clusters failed: %s", e, exc_info=True)
        return []

def get_cluster_info(cluster_id: str) -> Optional[Dict[str, Any]]:
    if not _QDRANT_CLOUD_BASE or not _QDRANT_ACCOUNT_ID:
        logger.warning("Cloud management variables not configured; cannot get cluster info.")
        return None
    url = f"{_QDRANT_CLOUD_BASE}/accounts/{_QDRANT_ACCOUNT_ID}/clusters/{cluster_id}"
    try:
        r = requests.get(url, headers=_cloud_headers(), timeout=30)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        logger.error("get_cluster_info failed: %s", e, exc_info=True)
        return None

def delete_cluster(cluster_id: str) -> bool:
    if not _QDRANT_CLOUD_BASE or not _QDRANT_ACCOUNT_ID or not _QDRANT_MANAGEMENT_API_KEY:
        raise RuntimeError("Cloud management credentials are not configured.")
    url = f"{_QDRANT_CLOUD_BASE}/accounts/{_QDRANT_ACCOUNT_ID}/clusters/{cluster_id}"
    try:
        r = requests.delete(url, headers=_cloud_headers(), timeout=60)
        if r.status_code in (200, 202, 204):
            logger.info("delete_cluster succeeded for %s", cluster_id)
            return True
        logger.error("delete_cluster returned %s: %s", r.status_code, r.text)
        return False
    except Exception as e:
        logger.error("delete_cluster failed: %s", e, exc_info=True)
        raise
