from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    db_path: str = "../data/quran.db"
    index_path: str = "../data/quran_bge_m3.index"
    metadata_path: str = "../data/ayah_metadata.csv"
    model_name: str = "BAAI/bge-m3"

    class Config:
        env_file = ".env"


settings = Settings()
