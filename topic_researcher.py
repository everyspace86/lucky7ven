
import sqlite3
import feedparser
from pathlib import Path
from datetime import datetime
from urllib.parse import quote

DB = Path("lucky7ven.db")
OUTPUT = Path("outputs/research")
OUTPUT.mkdir(parents=True, exist_ok=True)


def initialize(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS research_sources (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic TEXT NOT NULL,
            title TEXT NOT NULL,
            source_name TEXT,
            url TEXT NOT NULL,
            published TEXT,
            collected_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(topic, url)
        )
    """)
    conn.commit()


def search_news(topic):
    query = quote(topic)

    url = (
        "https://news.google.com/rss/search"
        f"?q={query}&hl=ko&gl=KR&ceid=KR:ko"
    )

    feed = feedparser.parse(url)
    results = []

    for entry in feed.entries[:15]:
        source = entry.get("source", {})
        source_name = (
            source.get("title", "")
            if isinstance(source, dict)
            else ""
        )

        results.append({
            "title": entry.get("title", ""),
            "source": source_name,
            "url": entry.get("link", ""),
            "published": entry.get("published", "")
        })

    return results


def research(topic, age, category):
    conn = sqlite3.connect(DB)
    initialize(conn)

    print("\n자료 조사 중:", topic)

    sources = search_news(topic)

    for item in sources:
        if not item["url"] or not item["title"]:
            continue

        conn.execute("""
            INSERT OR IGNORE INTO research_sources (
                topic, title, source_name, url, published
            ) VALUES (?, ?, ?, ?, ?)
        """, (
            topic,
            item["title"],
            item["source"],
            item["url"],
            item["published"]
        ))

    conn.commit()

    filename = datetime.now().strftime(
        "research_%Y%m%d_%H%M%S.md"
    )

    path = OUTPUT / filename

    lines = [
        "# LUCKY7VEN 콘텐츠 조사 보고서",
        "",
        f"- 조사일: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        f"- 대상 연령: {age}",
        f"- 분야: {category}",
        f"- 주제: {topic}",
        "",
        "## 수집된 공개 뉴스 자료",
        "",
        "아래 자료는 조사 후보입니다. 제목만으로 사실관계를 확정하지 마세요.",
        ""
    ]

    if sources:
        for i, item in enumerate(sources, 1):
            lines.extend([
                f"### {i}. {item['title']}",
                f"- 매체: {item['source'] or '미확인'}",
                f"- 게시일: {item['published'] or '미확인'}",
                f"- 원문: {item['url']}",
                ""
            ])
    else:
        lines.append("검색된 자료가 없습니다.")

    lines.extend([
        "## 제작 전 확인 사항",
        "",
        "- 원문을 직접 확인할 것",
        "- 사실과 의견을 구분할 것",
        "- 통계는 원출처와 조사 시점을 확인할 것",
        "- 타인의 문장을 그대로 복제하지 않을 것",
        "- 이미지 및 음원의 상업적 이용 권리를 확인할 것",
        "- 독자적인 분석과 설명을 추가할 것"
    ])

    path.write_text(
        "\n".join(lines),
        encoding="utf-8"
    )

    conn.close()

    print("\n조사 완료")
    print("수집 자료:", len(sources))
    print("보고서:", path)


def main():
    print("\nLUCKY7VEN TOPIC RESEARCHER")

    age = input("연령대: ").strip()
    category = input("카테고리: ").strip()
    topic = input("조사 주제: ").strip()

    if not topic:
        print("조사 주제를 입력하세요.")
        return

    research(topic, age, category)


if __name__ == "__main__":
    main()
