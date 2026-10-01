import os
import sqlite3

import requests

DB_PATH = "../data/quran.db"


def fetch_data(edition):
    url = f"http://api.alquran.cloud/v1/quran/{edition}"
    response = requests.get(url)
    response.raise_for_status()
    return response.json()["data"]["surahs"]


def main():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

    # Connect to SQLite (this creates the file if it doesn't exist)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # Create clean tables exactly as defined in your PRD
    print("Creating database schema...")
    c.execute("""CREATE TABLE IF NOT EXISTS surahs (
        id INTEGER PRIMARY KEY,
        name TEXT,
        english_name TEXT,
        revelation_type TEXT,
        total_ayahs INTEGER
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS ayahs (
        id INTEGER PRIMARY KEY,
        surah_id INTEGER,
        ayah_number INTEGER,
        arabic_text TEXT,
        translation_text TEXT,
        juz INTEGER,
        page INTEGER,
        FOREIGN KEY(surah_id) REFERENCES surahs(id)
    )""")

    print("Fetching Arabic text from API...")
    arabic_surahs = fetch_data("quran-uthmani")

    print("Fetching English translation (Sahih International) from API...")
    english_surahs = fetch_data("en.sahih")

    print("Populating SQLite database (this takes a few seconds)...")
    for ar_surah, en_surah in zip(arabic_surahs, english_surahs):
        # Insert Surah
        c.execute(
            """INSERT OR REPLACE INTO surahs (id, name, english_name, revelation_type, total_ayahs)
                     VALUES (?, ?, ?, ?, ?)""",
            (
                ar_surah["number"],
                ar_surah["name"],
                ar_surah["englishName"],
                ar_surah["revelationType"],
                len(ar_surah["ayahs"]),
            ),
        )

        # Insert Ayahs
        for ar_ayah, en_ayah in zip(ar_surah["ayahs"], en_surah["ayahs"]):
            c.execute(
                """INSERT OR REPLACE INTO ayahs (id, surah_id, ayah_number, arabic_text, translation_text, juz, page)
                         VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (
                    ar_ayah["number"],
                    ar_surah["number"],
                    ar_ayah["numberInSurah"],
                    ar_ayah["text"],
                    en_ayah["text"],
                    ar_ayah["juz"],
                    ar_ayah["page"],
                ),
            )

    conn.commit()
    conn.close()
    print(f"✅ Success! Perfect SQLite Database built at {DB_PATH}")


if __name__ == "__main__":
    main()
