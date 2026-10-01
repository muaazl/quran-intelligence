from fastapi import APIRouter, HTTPException

from routers.search import search_quran
from schemas import TopicDetailResponse

router = APIRouter(prefix="/api/topics", tags=["topics"])

CURATED_TOPICS = [
    {
        "id": "patience",
        "name": "Patience (Sabr)",
        "icon": "?",
        "description": "Verses about endurance, steadfastness, and trusting Allah's timing during trials.",
        "search_query": "patience, steadfastness, and enduring hardship",
    },
    {
        "id": "mercy",
        "name": "Mercy (Rahmah)",
        "icon": "??",
        "description": "God's infinite forgiveness, grace, compassion, and love for humanity.",
        "search_query": "Allah's mercy, forgiveness, and compassion",
    },
    {
        "id": "justice",
        "name": "Justice & Fairness",
        "icon": "??",
        "description": "Quranic principles on standing firm for justice, equity, and truth.",
        "search_query": "justice, fairness, equality, and standing up for truth",
    },
    {
        "id": "gratitude",
        "name": "Gratitude (Shukr)",
        "icon": "??",
        "description": "Recognizing blessings and the importance of being thankful.",
        "search_query": "gratitude, being thankful for blessings, and praising Allah",
    },
    {
        "id": "family",
        "name": "Family & Parents",
        "icon": "???????????",
        "description": "Guidance on treating parents well, marriage, and family bonds.",
        "search_query": "family, respecting parents, marriage, and treating relatives well",
    },
    {
        "id": "trials",
        "name": "Hardship & Trials",
        "icon": "???",
        "description": "Understanding why we are tested and finding comfort in difficult times.",
        "search_query": "hardship, tests of life, trials, and finding ease",
    },
]


@router.get("", response_model=dict)
def get_topics():
    return {"topics": CURATED_TOPICS}


@router.get("/{topic_id}", response_model=TopicDetailResponse)
async def get_topic_details(topic_id: str):
    topic = next((t for t in CURATED_TOPICS if t["id"] == topic_id), None)
    if not topic:
        raise HTTPException(status_code=404, detail="Topic not found")

    search_results = await search_quran(q=topic["search_query"], limit=15)

    return {"topic": topic, "ayahs": search_results["results"]}
