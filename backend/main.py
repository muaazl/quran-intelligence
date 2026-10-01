from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers import analytics, ayahs, search, surahs, topics
from services.ai_service import ai_service


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("?? Starting Server...")
    try:
        ai_service.load_resources()
    except Exception as e:
        print(f"Failed to load AI resources (expected if DB/Index not built yet): {e}")
    print("? System Ready! API is live.")
    yield
    print("?? Shutting down server.")


app = FastAPI(title="Quran Intelligence API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def read_root():
    return {"message": "Welcome to the Quran Intelligence Platform API"}


app.include_router(surahs.router)
app.include_router(ayahs.router)
app.include_router(topics.router)
app.include_router(search.router)
app.include_router(analytics.router)
