
from pydantic import BaseModel


class SurahBase(BaseModel):
    id: int
    name: str
    english_name: str
    revelation_type: str
    total_ayahs: int


class AyahBase(BaseModel):
    id: int
    surah_id: int
    ayah_number: int
    arabic_text: str
    translation_text: str
    juz: int
    page: int


class AyahWithRelevance(AyahBase):
    relevance_score: float | None = None
    similarity: float | None = None


class SurahDetailResponse(BaseModel):
    surah: SurahBase
    ayahs: list[AyahBase]


class AyahContextResponse(BaseModel):
    current: AyahBase
    previous: AyahBase | None = None
    next: AyahBase | None = None


class TopicResponse(BaseModel):
    id: str
    name: str
    icon: str
    description: str
    search_query: str


class TopicDetailResponse(BaseModel):
    topic: TopicResponse
    ayahs: list[AyahWithRelevance]


class SearchResponse(BaseModel):
    query: str
    results: list[AyahWithRelevance]


class AnalyticsResponse(BaseModel):
    word_frequency: list[dict]
    total_verses: int
