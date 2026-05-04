from contextlib import asynccontextmanager
from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import sqlite3
import faiss
from sentence_transformers import SentenceTransformer
import pandas as pd
import numpy as np
from collections import Counter
import re
import os

# --- Configuration ---
DB_PATH = "../data/quran.db"
INDEX_PATH = "../data/quran_bge_m3.index"
METADATA_PATH = "../data/ayah_metadata.csv"
MODEL_NAME = "BAAI/bge-m3"

# Global variables for AI & Search
model = None
faiss_index = None
df_metadata = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global model, faiss_index, df_metadata
    print("🚀 Starting Server...")
    
    print("1/3 Loading Metadata...")
    df_metadata = pd.read_csv(METADATA_PATH)
    
    print("2/3 Loading FAISS Vector Index...")
    faiss_index = faiss.read_index(INDEX_PATH)
    
    print("3/3 Loading Embedding Model (bge-m3)...")
    # This might take a few seconds on startup, but ensures instant searches later
    model = SentenceTransformer(MODEL_NAME)
    
    print("✅ System Ready! API is live.")
    yield
    print("🛑 Shutting down server.")

app = FastAPI(title="Quran Intelligence API", lifespan=lifespan)

# Enable CORS so our future React frontend (Vite) can communicate with this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Change this to localhost:5173 in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Helper: DB Connection ---
def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row # Returns dict-like rows
    return conn

# --- ENDPOINTS ---

@app.get("/")
def read_root():
    return {"message": "Welcome to the Quran Intelligence Platform API"}

@app.get("/api/surahs")
def get_all_surahs():
    """Fetch a list of all 114 Surahs"""
    conn = get_db_connection()
    surahs = conn.execute("SELECT id, name, english_name, revelation_type, total_ayahs FROM surahs ORDER BY id").fetchall()
    conn.close()
    return {"surahs": [dict(s) for s in surahs]}

@app.get("/api/surahs/{surah_id}")
def get_surah(surah_id: int):
    """Fetch all ayahs for a specific Surah"""
    conn = get_db_connection()
    surah = conn.execute("SELECT * FROM surahs WHERE id = ?", (surah_id,)).fetchone()
    if not surah:
        conn.close()
        raise HTTPException(status_code=404, detail="Surah not found")
    
    ayahs = conn.execute("SELECT * FROM ayahs WHERE surah_id = ? ORDER BY ayah_number", (surah_id,)).fetchall()
    conn.close()
    return {
        "surah": dict(surah),
        "ayahs": [dict(a) for a in ayahs]
    }

@app.get("/api/ayahs/{surah_id}/{ayah_number}")
def get_ayah_with_context(surah_id: int, ayah_number: int):
    """Fetch a specific Ayah and its surrounding context (previous/next)"""
    conn = get_db_connection()
    
    # Get current
    current = conn.execute("SELECT * FROM ayahs WHERE surah_id = ? AND ayah_number = ?", (surah_id, ayah_number)).fetchone()
    if not current:
        conn.close()
        raise HTTPException(status_code=404, detail="Ayah not found")
        
    # Get context (we use simple math; if they are cross-surah, we just keep it within the same surah for MVP)
    prev_ayah = conn.execute("SELECT * FROM ayahs WHERE surah_id = ? AND ayah_number = ?", (surah_id, ayah_number - 1)).fetchone()
    next_ayah = conn.execute("SELECT * FROM ayahs WHERE surah_id = ? AND ayah_number = ?", (surah_id, ayah_number + 1)).fetchone()
    
    conn.close()
    return {
        "current": dict(current),
        "previous": dict(prev_ayah) if prev_ayah else None,
        "next": dict(next_ayah) if next_ayah else None
    }

# --- TOPIC CURATION ---
# We define the topics manually, but use semantic search under the hood to find the best verses.
CURATED_TOPICS =[
    {"id": "patience", "name": "Patience (Sabr)", "icon": "⌛", "description": "Verses about endurance, steadfastness, and trusting Allah's timing during trials.", "search_query": "patience, steadfastness, and enduring hardship"},
    {"id": "mercy", "name": "Mercy (Rahmah)", "icon": "🤍", "description": "God's infinite forgiveness, grace, compassion, and love for humanity.", "search_query": "Allah's mercy, forgiveness, and compassion"},
    {"id": "justice", "name": "Justice & Fairness", "icon": "⚖️", "description": "Quranic principles on standing firm for justice, equity, and truth.", "search_query": "justice, fairness, equality, and standing up for truth"},
    {"id": "gratitude", "name": "Gratitude (Shukr)", "icon": "🤲", "description": "Recognizing blessings and the importance of being thankful.", "search_query": "gratitude, being thankful for blessings, and praising Allah"},
    {"id": "family", "name": "Family & Parents", "icon": "👨‍👩‍👧‍👦", "description": "Guidance on treating parents well, marriage, and family bonds.", "search_query": "family, respecting parents, marriage, and treating relatives well"},
    {"id": "trials", "name": "Hardship & Trials", "icon": "🌧️", "description": "Understanding why we are tested and finding comfort in difficult times.", "search_query": "hardship, tests of life, trials, and finding ease"},
]

@app.get("/api/topics")
def get_topics():
    """Return the list of curated topics"""
    return {"topics": CURATED_TOPICS}

@app.get("/api/topics/{topic_id}")
def get_topic_details(topic_id: str):
    """Fetch a topic and use the vector index to instantly pull its top 15 verses"""
    topic = next((t for t in CURATED_TOPICS if t["id"] == topic_id), None)
    if not topic:
        raise HTTPException(status_code=404, detail="Topic not found")
    
    # Reuse the smart search logic to get the verses for this topic
    search_results = search_quran(q=topic["search_query"], limit=15)
    
    return {
        "topic": topic,
        "ayahs": search_results["results"]
    }

@app.get("/api/search")
def search_quran(q: str = Query(..., min_length=2), limit: int = 10):
    """Smart Semantic Search using FAISS and bge-m3"""
    global model, faiss_index, df_metadata
    
    # 1. Convert user query to vector space
    query_vector = model.encode([q], normalize_embeddings=True)
    
    # 2. Search FAISS index
    distances, indices = faiss_index.search(np.array(query_vector).astype('float32'), limit)
    
    # 3. Retrieve DB records
    results = []
    conn = get_db_connection()
    
    for rank, idx in enumerate(indices[0]):
        if idx == -1: continue # FAISS empty hit
        
        # Look up surah/ayah using the metadata generated in Phase 1
        surah_id = int(df_metadata.iloc[idx]['surah_id'])
        ayah_id = int(df_metadata.iloc[idx]['ayah_id']) # ayah_id mapped to ayah_number
        score = float(distances[0][rank])
        
        # Fetch actual text from SQLite
        ayah_data = conn.execute("SELECT * FROM ayahs WHERE surah_id = ? AND ayah_number = ?", (surah_id, ayah_id)).fetchone()
        
        if ayah_data:
            ayah_dict = dict(ayah_data)
            ayah_dict['relevance_score'] = score
            results.append(ayah_dict)
            
    conn.close()
    return {"query": q, "results": results}

@app.get("/api/similar/{surah_id}/{ayah_number}")
def get_similar_ayahs(surah_id: int, ayah_number: int, limit: int = 5):
    """Find related verses using vector similarity"""
    global faiss_index, df_metadata
    
    # Find the FAISS index ID for this surah/ayah
    match = df_metadata[(df_metadata['surah_id'] == surah_id) & (df_metadata['ayah_id'] == ayah_number)]
    if match.empty:
        raise HTTPException(status_code=404, detail="Ayah not found in index")
        
    faiss_idx = match.index[0]
    
    # Reconstruct the vector for this specific Ayah directly from FAISS
    vector = np.zeros((1, faiss_index.d), dtype=np.float32)
    faiss_index.reconstruct(int(faiss_idx), vector[0])
    
    # We ask for limit + 1 because the top result will be the ayah itself (100% match)
    distances, indices = faiss_index.search(vector, limit + 1)
    
    results =[]
    conn = get_db_connection()
    
    for rank, idx in enumerate(indices[0]):
        if idx == faiss_idx or idx == -1:
            continue # Skip the exact same ayah
            
        sim_surah_id = int(df_metadata.iloc[idx]['surah_id'])
        sim_ayah_num = int(df_metadata.iloc[idx]['ayah_id'])
        
        ayah_data = conn.execute("SELECT * FROM ayahs WHERE surah_id = ? AND ayah_number = ?", (sim_surah_id, sim_ayah_num)).fetchone()
        if ayah_data:
            ayah_dict = dict(ayah_data)
            ayah_dict['similarity'] = float(distances[0][rank])
            results.append(ayah_dict)
            
    conn.close()
    
    # Ensure we only return 'limit' items (in case of skipping)
    return {"related": results[:limit]}

@app.get("/api/analytics/stats")
def get_analytics():
    conn = get_db_connection()
    # Fetch all translation text for frequency analysis
    all_ayahs = conn.execute("SELECT translation_text FROM ayahs").fetchall()
    conn.close()
    
    # Simple word frequency (excluding common stop words)
    stop_words = {'the', 'and', 'of', 'to', 'a', 'in', 'is', 'that', 'for', 'it', 'with', 'on', 'as', 'he', 'you', 'be', 'are'}
    all_text = " ".join([a['translation_text'].lower() for a in all_ayahs])
    words = re.findall(r'\b\w{4,}\b', all_text) # Only words 4+ chars
    
    filtered_words = [w for w in words if w not in stop_words]
    counts = Counter(filtered_words).most_common(10)
    
    return {
        "word_frequency": [{"word": w, "count": c} for w, c in counts],
        "total_verses": len(all_ayahs)
    }