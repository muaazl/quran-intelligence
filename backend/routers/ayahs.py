from fastapi import APIRouter, HTTPException

from database import get_db_connection_async
from schemas import AyahContextResponse

router = APIRouter(prefix="/api/ayahs", tags=["ayahs"])


@router.get("/{surah_id}/{ayah_number}", response_model=AyahContextResponse)
async def get_ayah_with_context(surah_id: int, ayah_number: int):
    async with await get_db_connection_async() as conn:
        async with conn.execute(
            "SELECT * FROM ayahs WHERE surah_id = ? AND ayah_number = ?",
            (surah_id, ayah_number),
        ) as cursor:
            current = await cursor.fetchone()

        if not current:
            raise HTTPException(status_code=404, detail="Ayah not found")

        async with conn.execute(
            "SELECT * FROM ayahs WHERE surah_id = ? AND ayah_number = ?",
            (surah_id, ayah_number - 1),
        ) as cursor:
            prev_ayah = await cursor.fetchone()

        async with conn.execute(
            "SELECT * FROM ayahs WHERE surah_id = ? AND ayah_number = ?",
            (surah_id, ayah_number + 1),
        ) as cursor:
            next_ayah = await cursor.fetchone()

    return {
        "current": dict(current),
        "previous": dict(prev_ayah) if prev_ayah else None,
        "next": dict(next_ayah) if next_ayah else None,
    }
