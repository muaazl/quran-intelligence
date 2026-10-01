import faiss
import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer

from config import settings


class AIService:
    def __init__(self):
        self.model = None
        self.faiss_index = None
        self.df_metadata = None

    def load_resources(self):
        print("1/3 Loading Metadata...")
        self.df_metadata = pd.read_csv(settings.metadata_path)

        print("2/3 Loading FAISS Vector Index...")
        self.faiss_index = faiss.read_index(settings.index_path)

        print("3/3 Loading Embedding Model (bge-m3)...")
        self.model = SentenceTransformer(settings.model_name)
        print("? AI Resources Loaded.")

    def search_similar(self, query: str, limit: int = 10):
        if not self.model or not self.faiss_index:
            raise RuntimeError("AI resources not loaded")

        query_vector = self.model.encode([query], normalize_embeddings=True)
        distances, indices = self.faiss_index.search(
            np.array(query_vector).astype("float32"), limit
        )
        return distances, indices

    def get_metadata(self, idx: int):
        if idx == -1:
            return None
        return self.df_metadata.iloc[idx]

    def get_faiss_index(self):
        return self.faiss_index

    def get_df_metadata(self):
        return self.df_metadata


ai_service = AIService()
