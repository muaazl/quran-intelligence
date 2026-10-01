import re
from collections import Counter

from fastapi import APIRouter

from database import get_db_connection_async
from schemas import AnalyticsResponse

router = APIRouter(prefix="/api/analytics", tags=["analytics"])


@router.get("/stats", response_model=AnalyticsResponse)
async def get_analytics():
    async with await get_db_connection_async() as conn:
        async with conn.execute("SELECT translation_text FROM ayahs") as cursor:
            all_ayahs = await cursor.fetchall()

    stop_words = {
        "the",
        "and",
        "of",
        "to",
        "a",
        "in",
        "is",
        "that",
        "for",
        "it",
        "with",
        "on",
        "as",
        "he",
        "you",
        "be",
        "are",
    }
    all_text = " ".join([a["translation_text"].lower() for a in all_ayahs])
    words = re.findall(r"\b\w{4,}\b", all_text)

    filtered_words = [w for w in words if w not in stop_words]
    counts = Counter(filtered_words).most_common(10)

    return {
        "word_frequency": [{"word": w, "count": c} for w, c in counts],
        "total_verses": len(all_ayahs),
    }
