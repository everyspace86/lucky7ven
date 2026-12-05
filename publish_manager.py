
import sqlite3
import json
import os
import hashlib
from pathlib import Path

DB = "lucky7ven.db"
CONTENT_DIR = Path("content/ready")

PLATFORMS = [
    "naver_blog",
    "instagram",
    "youtube_shorts",
    "website"
]


def connect():
    return sqlite3.connect(DB)


def file_hash(path):
    h = hashlib.sha256()

    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)

    return h.hexdigest()


def register_content():

    if not CONTENT_DIR.exists():
        print("콘텐츠 폴더가 없습니다.")
        return

    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS publish_queue (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        content_id INTEGER,
        platform TEXT NOT NULL,
        title TEXT,
        content TEXT,
        media_path TEXT,
        status TEXT DEFAULT 'pending',
        scheduled_at TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS publish_files (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        file_hash TEXT UNIQUE,
        file_path TEXT,
        registered_at TEXT DEFAULT CURRENT_TIMESTAMP
    )
    """)

    files = list(CONTENT_DIR.glob("*.json"))

    for path in files:

        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)

            platform = data.get("platform")

            if platform not in PLATFORMS:
                continue

            digest = file_hash(path)

            cursor.execute(
                "INSERT OR IGNORE INTO publish_files "
                "(file_hash, file_path) VALUES (?, ?)",
                (digest, str(path))
            )

            if cursor.rowcount == 0:
                continue

            cursor.execute("""
            INSERT INTO publish_queue
            (platform, title, content, media_path, status)
            VALUES (?, ?, ?, ?, 'pending')
            """, (
                platform,
                data.get("title", ""),
                data.get("content", ""),
                "",
            ))

            print("[등록 완료]", path.name, platform)

        except Exception as e:
            print("[오류]", path.name, str(e))

    conn.commit()
    conn.close()

    print("\n배포 대기열 등록 완료")


def show_queue():

    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT id, platform, title, status, created_at
    FROM publish_queue
    ORDER BY id DESC
    """)

    rows = cursor.fetchall()

    print("\n=== Lucky7ven 배포 대기열 ===")

    for row in rows:
        print(row)

    conn.close()


if __name__ == "__main__":

    register_content()
    show_queue()
