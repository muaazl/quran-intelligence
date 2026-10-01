import numpy as np
from fastapi import APIRouter, HTTPException, Query

from database import get_db_connection_async
from schemas import SearchResponse
from services.ai_service import ai_service

router = APIRouter(prefix="/api", tags=["search"])


@router.get("/search", response_model=SearchResponse)
async def search_quran(q: str = Query(..., min_length=2), limit: int = 10):
    distances, indices = ai_service.search_similar(q, limit)

    results = []
    async with await get_db_connection_async() as conn:
        for rank, idx in enumerate(indices[0]):
            metadata = ai_service.get_metadata(idx)
            if metadata is None:
                continue

            surah_id = int(metadata["surah_id"])
            ayah_id = int(metadata["ayah_id"])
            score = float(distances[0][rank])

            async with conn.execute(
                "SELECT * FROM ayahs WHERE surah_id = ? AND ayah_number = ?",
                (surah_id, ayah_id),
            ) as cursor:
                ayah_data = await cursor.fetchone()

            if ayah_data:
                ayah_dict = dict(ayah_data)
                ayah_dict["relevance_score"] = score
                results.append(ayah_dict)

    return {"query": q, "results": results}


@router.get("/similar/{surah_id}/{ayah_number}", response_model=dict)
async def get_similar_ayahs(surah_id: int, ayah_number: int, limit: int = 5):
    df_metadata = ai_service.get_df_metadata()
    faiss_index = ai_service.get_faiss_index()

    if df_metadata is None or faiss_index is None:
        raise HTTPException(status_code=503, detail="AI services not initialized")

    match = df_metadata[
        (df_metadata["surah_id"] == surah_id) & (df_metadata["ayah_id"] == ayah_number)
    ]
    if match.empty:
        raise HTTPException(status_code=404, detail="Ayah not found in index")

    faiss_idx = match.index[0]

    vector = np.zeros((1, faiss_index.d), dtype=np.float32)
    faiss_index.reconstruct(int(faiss_idx), vector[0])

    distances, indices = faiss_index.search(vector, limit + 1)

    results = []
    async with await get_db_connection_async() as conn:
        for rank, idx in enumerate(indices[0]):
            if idx == faiss_idx or idx == -1:
                continue

            metadata = ai_service.get_metadata(idx)
            sim_surah_id = int(metadata["surah_id"])
            sim_ayah_num = int(metadata["ayah_id"])

            async with conn.execute(
                "SELECT * FROM ayahs WHERE surah_id = ? AND ayah_number = ?",
                (sim_surah_id, sim_ayah_num),
            ) as cursor:
                ayah_data = await cursor.fetchone()

            if ayah_data:
                ayah_dict = dict(ayah_data)
                ayah_dict["similarity"] = float(distances[0][rank])
                results.append(ayah_dict)

    return {"related": results[:limit]}
