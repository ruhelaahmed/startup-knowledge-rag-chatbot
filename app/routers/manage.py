# app/routers/manage.py
from fastapi import APIRouter, HTTPException
from app.core import qdrant_db

router = APIRouter()

@router.get("/collections")
def list_collections():
    return {"collections": qdrant_db.list_collections()}

@router.get("/collection/{name}")
def collection_info(name: str):
    info = qdrant_db.get_collection_info(name)
    if info is None:
        raise HTTPException(status_code=404, detail="Collection not found")
    return {"info": info}

@router.delete("/collection/{name}")
def delete_collection(name: str):
    try:
        qdrant_db.delete_collection(name)
        return {"status": "deleted", "collection": name}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Cluster endpoints (Qdrant Cloud)
@router.get("/clusters")
def clusters():
    return {"clusters": qdrant_db.list_clusters()}

@router.get("/cluster/{cluster_id}")
def cluster_info(cluster_id: str):
    info = qdrant_db.get_cluster_info(cluster_id)
    if not info:
        raise HTTPException(status_code=404, detail="Cluster not found")
    return {"info": info}

@router.delete("/cluster/{cluster_id}")
def delete_cluster(cluster_id: str):
    try:
        ok = qdrant_db.delete_cluster(cluster_id)
        return {"deleted": ok, "cluster_id": cluster_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
