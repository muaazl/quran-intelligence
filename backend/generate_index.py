import sqlite3
import pandas as pd
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from tqdm import tqdm
import os

# --- Configuration ---
DB_PATH = "../data/quran.db"               # Path to your SQLite DB
INDEX_SAVE_PATH = "../data/quran_bge_m3.index"
METADATA_SAVE_PATH = "../data/ayah_metadata.csv"
MODEL_NAME = "BAAI/bge-m3"

# Note: bge-m3 outputs embeddings with 1024 dimensions.
EMBEDDING_DIM = 1024 

def fetch_quran_data(db_path):
    print("Connecting to database...")
    conn = sqlite3.connect(db_path)
    
    # Clean, simple query using our newly built SQLite db
    query = """
        SELECT 
            surah_id, 
            ayah_number as ayah_id, 
            arabic_text, 
            translation_text
        FROM ayahs
        ORDER BY surah_id, ayah_number;
    """
    
    try:
        df = pd.read_sql_query(query, conn)
        print(f"Successfully loaded {len(df)} ayahs from the database.")
        return df
    except Exception as e:
        print(f"Error querying DB: {e}")
        return pd.DataFrame()
    finally:
        conn.close()

def main():
    # 1. Fetch Data
    df = fetch_quran_data(DB_PATH)
    if df.empty:
        return

    # 2. Prepare text for embedding
    # We combine Arabic and English so the multi-lingual model grasps the full depth.
    print("Preparing text for semantic embeddings...")
    texts_to_embed =[]
    for _, row in df.iterrows():
        # Contextualizing it heavily helps the model understand religious concepts
        combined_text = f"Quran Verse - Surah {row['surah_id']} Ayah {row['ayah_id']}\nArabic: {row['arabic_text']}\nTranslation: {row['translation_text']}"
        texts_to_embed.append(combined_text)

    # 3. Load the BAAI/bge-m3 Model
    print(f"Loading {MODEL_NAME} model (this may take a minute to download on first run)...")
    model = SentenceTransformer(MODEL_NAME)

    # 4. Generate Embeddings
    print("Generating embeddings (Grab a coffee, this will take a few minutes)...")
    # bge-m3 is powerful; batch_size 32 or 64 is safe for most CPUs.
    embeddings = model.encode(texts_to_embed, show_progress_bar=True, batch_size=32, normalize_embeddings=True)
    
    # 5. Build and Save FAISS Index
    print("Building FAISS vector index...")
    # Using Inner Product (cosine similarity) since we normalized the embeddings
    index = faiss.IndexFlatIP(EMBEDDING_DIM) 
    index.add(np.array(embeddings).astype('float32'))
    
    faiss.write_index(index, INDEX_SAVE_PATH)
    print(f"FAISS index saved successfully to {INDEX_SAVE_PATH}")

    # 6. Save a quick lookup CSV for the index mapping (optional but highly recommended for the backend)
    # The FAISS index ID (0 to 6235) maps perfectly to the row index of this CSV.
    df.to_csv(METADATA_SAVE_PATH, index=False)
    print(f"Metadata saved successfully to {METADATA_SAVE_PATH}")
    print("Phase 1 Complete! The vector database is ready.")

if __name__ == "__main__":
    # Ensure data directory exists
    os.makedirs("../data", exist_ok=True)
    main()