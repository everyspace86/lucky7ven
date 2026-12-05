
import sqlite3
from pathlib import Path
from datetime import datetime

DB = Path("lucky7ven.db")


def connect():
    if not DB.exists():
        raise FileNotFoundError(
            "lucky7ven.db가 없습니다. setup_database.py를 먼저 실행하세요."
        )

    conn = sqlite3.connect(DB)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize():
    conn = connect()

    conn.executescript("""
    CREATE TABLE IF NOT EXISTS copyright_assets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        content_job_id INTEGER,
        asset_name TEXT NOT NULL,
        asset_type TEXT NOT NULL,
        source_url TEXT,
        license_name TEXT NOT NULL,
        commercial_allowed INTEGER NOT NULL DEFAULT 0,
        permission_verified INTEGER NOT NULL DEFAULT 0,
        attribution_required INTEGER NOT NULL DEFAULT 1,
        attribution_text TEXT,
        expiry_date TEXT,
        notes TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS content_sources (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        content_job_id INTEGER NOT NULL,
        source_title TEXT NOT NULL,
        source_url TEXT NOT NULL,
        source_type TEXT,
        usage_notes TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS content_reviews (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        content_job_id INTEGER NOT NULL,
        original_contribution INTEGER DEFAULT 0,
        factual_check INTEGER DEFAULT 0,
        similarity_check INTEGER DEFAULT 0,
        rights_check INTEGER DEFAULT 0,
        human_approval INTEGER DEFAULT 0,
        review_status TEXT DEFAULT 'HOLD',
        review_notes TEXT,
        reviewed_at DATETIME DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS publishing_approvals (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        content_job_id INTEGER NOT NULL,
        platform TEXT NOT NULL,
        approval_status TEXT DEFAULT 'PENDING',
        approved_by TEXT,
        approved_at DATETIME
    );
    """)

    conn.commit()
    conn.close()

    print("저작권 관리 DB 초기화 완료")


def register_asset():
    print("\n=== 저작물 등록 ===")

    job_id = input("콘텐츠 작업번호 (없으면 Enter): ").strip()
    name = input("파일/자료 이름: ").strip()
    asset_type = input("종류 (IMAGE/VIDEO/MUSIC/FONT/DATA): ").strip()
    url = input("원본 URL 또는 파일 경로: ").strip()
    license_name = input("라이선스명: ").strip()

    commercial = input("상업적 이용 허용 확인 (y/n): ").lower()
    permission = input("사용 권한 확인 완료 (y/n): ").lower()
    attribution = input("출처 표시 의무 (y/n): ").lower()

    attribution_text = ""
    if attribution == "y":
        attribution_text = input("표시할 출처 문구: ").strip()

    expiry = input("라이선스 만료일 (YYYY-MM-DD, 없으면 Enter): ").strip()
    notes = input("비고: ").strip()

    conn = connect()

    conn.execute("""
        INSERT INTO copyright_assets (
            content_job_id, asset_name, asset_type,
            source_url, license_name, commercial_allowed,
            permission_verified, attribution_required,
            attribution_text, expiry_date, notes
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        int(job_id) if job_id else None,
        name,
        asset_type,
        url,
        license_name,
        int(commercial == "y"),
        int(permission == "y"),
        int(attribution == "y"),
        attribution_text,
        expiry or None,
        notes
    ))

    conn.commit()
    conn.close()

    print("자료 등록 완료")


def register_source():
    print("\n=== 참고자료 출처 등록 ===")

    job_id = int(input("콘텐츠 작업번호: "))
    title = input("자료 제목: ").strip()
    url = input("자료 URL: ").strip()
    source_type = input("자료 유형: ").strip()
    notes = input("어떤 내용을 참고했는지: ").strip()

    conn = connect()

    exists = conn.execute(
        "SELECT id FROM content_jobs WHERE id = ?",
        (job_id,)
    ).fetchone()

    if not exists:
        conn.close()
        print("존재하지 않는 작업번호입니다.")
        return

    conn.execute("""
        INSERT INTO content_sources (
            content_job_id, source_title,
            source_url, source_type, usage_notes
        ) VALUES (?, ?, ?, ?, ?)
    """, (job_id, title, url, source_type, notes))

    conn.commit()
    conn.close()

    print("출처 등록 완료")


def review_content():
    print("\n=== 콘텐츠 게시 전 검수 ===")

    job_id = int(input("콘텐츠 작업번호: "))

    conn = connect()

    job = conn.execute(
        "SELECT id, topic, platform FROM content_jobs WHERE id = ?",
        (job_id,)
    ).fetchone()

    if not job:
        conn.close()
        print("작업번호가 존재하지 않습니다.")
        return

    print("\n주제:", job[1])
    print("플랫폼:", job[2])

    asset_rows = conn.execute("""
        SELECT asset_name, commercial_allowed,
               permission_verified, attribution_required,
               attribution_text, expiry_date
        FROM copyright_assets
        WHERE content_job_id = ?
    """, (job_id,)).fetchall()

    print("\n등록된 자료:", len(asset_rows), "개")

    asset_ok = True
    today = datetime.now().date()

    for asset in asset_rows:
        name, commercial, verified, required, attribution, expiry = asset

        valid = bool(commercial and verified)

        if required and not attribution:
            valid = False

        if expiry:
            try:
                if datetime.strptime(expiry, "%Y-%m-%d").date() < today:
                    valid = False
            except ValueError:
                valid = False

        print(name, ":", "확인" if valid else "보류")

        if not valid:
            asset_ok = False

    print("\n아래 항목을 확인하세요.")
    print("1. 독자적인 기획과 창작적 기여")
    print("2. 사실관계 및 정보 정확성")
    print("3. 기존 콘텐츠와의 유사성")
    print("4. 모든 이미지·음원·자료의 사용 권한")

    original = input("독자적인 창작 기여 확인 (y/n): ").lower() == "y"
    factual = input("사실관계 검증 완료 (y/n): ").lower() == "y"
    similarity = input("유사성 검토 완료 (y/n): ").lower() == "y"
    rights = input("저작권 및 라이선스 확인 완료 (y/n): ").lower() == "y"
    human = input("사람의 최종 검수 승인 (y/n): ").lower() == "y"

    notes = input("검수 메모: ")

    passed = all([
        original,
        factual,
        similarity,
        rights,
        human,
        asset_ok
    ])

    status = "PASS" if passed else "HOLD"

    conn.execute("""
        INSERT INTO content_reviews (
            content_job_id, original_contribution,
            factual_check, similarity_check,
            rights_check, human_approval,
            review_status, review_notes
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        job_id,
        int(original),
        int(factual),
        int(similarity),
        int(rights and asset_ok),
        int(human),
        status,
        notes
    ))

    conn.commit()
    conn.close()

    print("\n==============================")
    print("검수 결과:", status)
    print("PASS = 게시 승인 검토 가능")
    print("HOLD = 수정 및 추가 확인 필요")
    print("==============================")


def main():
    initialize()

    while True:
        print("""
=================================
      LUCKY7VEN COPYRIGHT GUARD
=================================
1. 이미지·음원·자료 등록
2. 콘텐츠 참고자료 출처 등록
3. 콘텐츠 게시 전 검수
0. 종료
""")

        choice = input("선택: ")

        if choice == "1":
            register_asset()
        elif choice == "2":
            register_source()
        elif choice == "3":
            review_content()
        elif choice == "0":
            break
        else:
            print("잘못된 선택입니다.")


if __name__ == "__main__":
    main()
