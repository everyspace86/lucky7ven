
import os
import sqlite3
from pathlib import Path
from datetime import datetime

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

DB = Path("lucky7ven.db")
MODEL = os.getenv("OPENAI_MODEL", "gpt-6-luna")
OUTPUT = Path("outputs/content")

OUTPUT.mkdir(parents=True, exist_ok=True)

client = OpenAI()


def generate(job_id):

    conn = sqlite3.connect(DB)

    job = conn.execute("""
        SELECT age_group, category, topic, platform
        FROM content_jobs
        WHERE id = ?
    """, (job_id,)).fetchone()

    conn.close()

    if not job:
        raise ValueError("작업번호를 찾을 수 없습니다.")

    age, category, topic, platform = job

    prompt = f"""
당신은 Lucky7ven의 오리지널 콘텐츠 전문 작가입니다.

대상: {age}
분야: {category}
주제: {topic}
플랫폼: {platform}

다음 조건으로 콘텐츠를 작성하세요.

1. 독창적인 제목 5개
2. 대표 제목 1개
3. 유익한 도입부
4. 본문 소제목 5개
5. 구체적인 설명과 실용적인 사례
6. 핵심 요약
7. 검색 키워드 10개
8. 해시태그 10개
9. 참고 및 사실 확인이 필요한 항목

허위 통계 금지.
타인의 글 복사 금지.
확인되지 않은 사실 단정 금지.
독창적인 분석과 실용적 가치를 제공하세요.

우선 블로그 원고 하나만 완성하세요.
"""

    print("\nGPT 콘텐츠 생성 중...")

    response = client.responses.create(
        model=MODEL,
        input=prompt,
        max_output_tokens=3000
    )

    result = response.output_text

    if not result:
        raise RuntimeError("생성된 콘텐츠가 없습니다.")

    filename = datetime.now().strftime(
        "blog_%Y%m%d_%H%M%S.md"
    )

    filepath = OUTPUT / filename

    filepath.write_text(result, encoding="utf-8")

    conn = sqlite3.connect(DB)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS generated_contents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_id INTEGER NOT NULL,
            filename TEXT NOT NULL,
            model TEXT NOT NULL,
            status TEXT DEFAULT 'DRAFT',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.execute("""
        INSERT INTO generated_contents
        (job_id, filename, model, status)
        VALUES (?, ?, ?, 'DRAFT')
    """, (job_id, str(filepath), MODEL))

    conn.commit()
    conn.close()

    print("\n콘텐츠 생성 성공!")
    print("저장 위치:", filepath)
    print("상태: DRAFT")


def main():

    print("LUCKY7VEN CONTENT ENGINE")

    job_id = int(input("콘텐츠 작업번호: "))

    try:
        generate(job_id)

    except Exception as e:
        print("\n오류 발생:", str(e))


if __name__ == "__main__":
    main()
