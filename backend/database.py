import sqlite3
import aiosqlite
from config import settings
from contextlib import asynccontextmanager

@asynccontextmanager
async def get_db_connection_async():
    async with aiosqlite.connect(settings.db_path) as conn:
        conn.row_factory = aiosqlite.Row
        yield conn



def get_db_connection():
    conn = sqlite3.connect(settings.db_path)
    conn.row_factory = sqlite3.Row
    return conn
