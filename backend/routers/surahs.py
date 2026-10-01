from fastapi import APIRouter, HTTPException

from database import get_db_connection_async
from schemas import SurahDetailResponse

router = APIRouter(prefix="/api/surahs", tags=["surahs"])


@router.get("", response_model=dict)
async def get_all_surahs():
    async with await get_db_connection_async() as conn:
        async with conn.execute(
            "SELECT id, name, english_name, revelation_type, total_ayahs FROM surahs ORDER BY id"
        ) as cursor:
            surahs = await cursor.fetchall()
    return {"surahs": [dict(s) for s in surahs]}


@router.get("/{surah_id}", response_model=SurahDetailResponse)
async def get_surah(surah_id: int):
    async with await get_db_connection_async() as conn:
        async with conn.execute(
            "SELECT * FROM surahs WHERE id = ?", (surah_id,)
        ) as cursor:
            surah = await cursor.fetchone()

        if not surah:
            raise HTTPException(status_code=404, detail="Surah not found")

        async with conn.execute(
            "SELECT * FROM ayahs WHERE surah_id = ? ORDER BY ayah_number", (surah_id,)
        ) as cursor:
            ayahs = await cursor.fetchall()

    return {"surah": dict(surah), "ayahs": [dict(a) for a in ayahs]}
