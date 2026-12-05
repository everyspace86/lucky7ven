
import sqlite3
import os

db_path = "lucky7ven.db"

if not os.path.exists(db_path):
    print("데이터베이스 파일이 없습니다.")
else:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT name FROM sqlite_master WHERE type = ?",
        ("table",)
    )

    tables = cursor.fetchall()

    print("=== Lucky7ven 데이터베이스 확인 ===")
    print("DB 연결 성공")
    print("테이블 목록:")

    for table in tables:
        print("-", table[0])

    conn.close()
    print("DB 연결 종료")
