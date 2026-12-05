
import os
import sqlite3
from pathlib import Path

from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError

BASE_DIR = Path(__file__).resolve().parent
VIDEO_DIR = BASE_DIR / "content" / "shorts"
TOKEN_FILE = BASE_DIR / "token.json"
DB_FILE = BASE_DIR / "lucky7ven.db"

SCOPES = [
    "https://www.googleapis.com/auth/youtube.readonly",
    "https://www.googleapis.com/auth/youtube.upload"
]


def connect_youtube():

    if not TOKEN_FILE.exists():
        raise FileNotFoundError("token.json 인증 파일이 없습니다.")

    credentials = Credentials.from_authorized_user_file(
        str(TOKEN_FILE), SCOPES
    )

    if credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())
        TOKEN_FILE.write_text(
            credentials.to_json(),
            encoding="utf-8"
        )

    if not credentials.valid:
        raise RuntimeError("인증이 유효하지 않습니다. OAuth 재인증이 필요합니다.")

    return build("youtube", "v3", credentials=credentials)


def prepare_database():

    conn = sqlite3.connect(DB_FILE)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS publish_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            queue_id INTEGER,
            platform TEXT,
            status TEXT,
            result_message TEXT,
            published_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


def find_videos():

    if not VIDEO_DIR.exists():
        return []

    return sorted(
        VIDEO_DIR.rglob("*.mp4"),
        key=lambda p: p.stat().st_mtime,
        reverse=True
    )


def upload_video(youtube, video_path, title):

    description = (
        "Lucky7ven에서 제작한 정보 콘텐츠입니다.\n\n"
        "유용한 정보를 꾸준히 전달하겠습니다.\n\n"
        "#Lucky7ven #Shorts"
    )

    body = {
        "snippet": {
            "title": title[:100],
            "description": description,
            "tags": ["Lucky7ven", "Shorts", "정보"],
            "categoryId": "22"
        },
        "status": {
            "privacyStatus": "private",
            "selfDeclaredMadeForKids": False
        }
    }

    media = MediaFileUpload(
        str(video_path),
        mimetype="video/mp4",
        chunksize=8 * 1024 * 1024,
        resumable=True
    )

    request = youtube.videos().insert(
        part="snippet,status",
        body=body,
        media_body=media,
        notifySubscribers=False
    )

    print("\nYouTube 업로드 시작...")

    response = None

    while response is None:
        status, response = request.next_chunk()

        if status:
            print(f"업로드 진행률: {int(status.progress() * 100)}%")

    video_id = response["id"]
    video_url = f"https://www.youtube.com/watch?v={video_id}"

    conn = sqlite3.connect(DB_FILE)

    conn.execute("""
        INSERT INTO publish_history
        (platform, status, result_message)
        VALUES (?, ?, ?)
    """, ("youtube_shorts", "success", video_url))

    conn.commit()
    conn.close()

    print("\n===== 업로드 완료 =====")
    print("영상 제목:", title)
    print("영상 ID:", video_id)
    print("영상 주소:", video_url)
    print("공개 상태: 비공개")

    return video_id


def main():

    print("=" * 45)
    print("LUCKY7VEN YOUTUBE PUBLISHER")
    print("=" * 45)

    prepare_database()

    videos = find_videos()

    if not videos:
        print("MP4 영상이 없습니다.")
        print("먼저 media_engine.py로 영상을 제작하세요.")
        return

    print("\n업로드 가능한 영상 목록")

    for i, video in enumerate(videos, 1):
        print(f"{i}. {video.name}")

    choice = input("\n업로드할 영상 번호 선택: ").strip()

    if not choice.isdigit():
        print("올바른 번호를 입력하세요.")
        return

    index = int(choice) - 1

    if index < 0 or index >= len(videos):
        print("잘못된 번호입니다.")
        return

    selected = videos[index]

    default_title = selected.stem.replace("_", " ")
    title = input(
        f"영상 제목 [{default_title}]: "
    ).strip() or default_title

    print("\n선택한 영상:", selected)
    print("제목:", title)
    print("공개 설정: 비공개")

    confirm = input("\n실제 YouTube 업로드를 진행할까요? (Y/N): ")

    if confirm.strip().upper() != "Y":
        print("업로드를 취소했습니다.")
        return

    youtube = connect_youtube()

    try:
        upload_video(youtube, selected, title)

    except HttpError as error:
        print("YouTube API 오류:", error)

        conn = sqlite3.connect(DB_FILE)
        conn.execute("""
            INSERT INTO publish_history
            (platform, status, result_message)
            VALUES (?, ?, ?)
        """, ("youtube_shorts", "failed", str(error)[:2000]))
        conn.commit()
        conn.close()

    except Exception as error:
        print("업로드 오류:", error)


if __name__ == "__main__":
    main()
