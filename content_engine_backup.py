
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


def get_job(job_id):
    conn = sqlite3.connect(DB)

    job = conn.execute("""
        SELECT age_group, category, topic, platform
        FROM content_jobs
        WHERE id = ?
    """, (job_id,)).fetchone()

    conn.close()

    if not job:
        raise ValueError("존재하지 않는 콘텐츠 작업번호입니다.")

    return job


def get_sources(topic):
    conn = sqlite3.connect(DB)

    rows = conn.execute("""
        SELECT title, source_name, url, published
        FROM research_sources
        WHERE topic = ?
        ORDER BY id DESC
        LIMIT 10
    """, (topic,)).fetchall()

    conn.close()

    return rows


def create_prompt(job, sources):
    age, category, topic, platform = job

    source_text = "\n".join(
        f"- 제목: {s[0]}\n"
        f"  매체: {s[1]}\n"
        f"  URL: {s[2]}\n"
        f"  게시일: {s[3]}"
        for s in sources
    )

    if not source_text:
        source_text = "등록된 참고자료가 없습니다."

    return f"""
당신은 Lucky7ven의 오리지널 콘텐츠 제작 책임자입니다.

[콘텐츠 정보]
대상 연령: {age}
분야: {category}
주제: {topic}
주요 플랫폼: {platform}

[조사 자료]
{source_text}

[조사 및 작성 원칙]
1. 최신 정보가 필요한 주제는 웹 검색을 통해 검증하세요.
2. 공공기관, 공식 통계, 제조사, 공식 문서를 우선하세요.
3. 자료 제목만으로 확인되지 않은 사실을 단정하지 마세요.
4. 확인되지 않은 숫자나 통계를 만들지 마세요.
5. 다른 사람의 문장, 기사, 블로그 글을 복사하지 마세요.
6. 원문을 단순히 바꿔 쓰는 방식으로 작성하지 마세요.
7. 독자적인 설명, 비교, 사례, 실용적 분석을 제공하세요.
8. 사실과 의견을 구분하세요.
9. 출처 URL과 확인이 필요한 사실을 명시하세요.
10. 저작권이 있는 이미지, 음악, 영상 사용을 전제로 하지 마세요.

[제작 결과물]

A. 콘텐츠 기획
- 타깃 독자
- 독자가 원하는 정보
- 콘텐츠 차별점
- 콘텐츠의 실질적 효용

B. 블로그 원고
- 검색 친화적인 제목 5개
- 대표 제목 1개
- 도입부
- 본문 소제목 5개 이상
- 구체적인 설명과 독자적인 분석
- 결론 및 요약

C. 유튜브 영상 대본
- 도입부
- 본문
- 마무리
- 장면별 화면 구성 제안

D. 쇼츠 대본
- 약 30~60초 분량
- 시작 3초의 관심 유도
- 핵심 정보
- 자연스러운 마무리

E. 인스타그램 문안
- 게시글
- 해시태그

F. 이미지 제작 지시서
- 직접 생성할 썸네일 프롬프트
- 이미지에 필요한 구성 요소

G. SEO
- 주요 키워드
- 보조 키워드
- 메타 설명

H. 검증 보고서
- 확인된 사실
- 추가 확인이 필요한 사실
- 참고한 출처와 URL
- 저작권 검토 사항

모든 결과물은 독창적이고 유익해야 합니다.
사실 확인이 불가능한 부분은 확인 필요라고 표시하세요.
"""


def generate(job_id):
    if not DB.exists():
        raise FileNotFoundError("데이터베이스가 없습니다.")

    job = get_job(job_id)
    sources = get_sources(job[2])

    print("\n콘텐츠 조사 및 제작 시작")
    print("연령:", job[0])
    print("분야:", job[1])
    print("주제:", job[2])
    print("플랫폼:", job[3])
    print("참고자료:", len(sources))

    prompt = create_prompt(job, sources)

    response = client.responses.create(
    model=MODEL,
    input=prompt,
    max_output_tokens=4000

    )

    result = response.output_text

    if not result:
        raise RuntimeError("AI 콘텐츠 생성 결과가 비어 있습니다.")

    filename = datetime.now().strftime(
        "lucky7ven_%Y%m%d_%H%M%S.md"
    )

    filepath = OUTPUT / filename

    filepath.write_text(
        result,
        encoding="utf-8"
    )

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

    print("\n================================")
    print("LUCKY7VEN CONTENT GENERATED")
    print("================================")
    print("저장 위치:", filepath)
    print("상태: DRAFT")
    print("게시 승인: 필요")

    return filepath


def main():
    print("\nLUCKY7VEN ORIGINAL CONTENT ENGINE")

    job_id = int(input("콘텐츠 작업번호 입력: "))

    try:
        filepath = generate(job_id)
        print("\n제작 완료:", filepath)

    except Exception as error:
        print("\n제작 실패:", error)


if __name__ == "__main__":
    main()
