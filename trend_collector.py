
import sqlite3
import time
from datetime import datetime
from pathlib import Path

import pandas as pd
from pytrends.request import TrendReq

DB = Path("lucky7ven.db")
OUTPUT = Path("outputs/trends")
OUTPUT.mkdir(parents=True, exist_ok=True)


def initialize(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS trend_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            age_group TEXT,
            category TEXT,
            keyword TEXT NOT NULL,
            interest_score INTEGER,
            source TEXT,
            collected_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()


def load_keywords(conn):
    return conn.execute("""
        SELECT ag.name, c.name, s.name
        FROM subtopics s
        JOIN categories c ON s.category_id = c.id
        JOIN age_groups ag ON c.age_group_id = ag.id
        ORDER BY ag.id, c.id, s.id
    """).fetchall()


def collect_trends():
    if not DB.exists():
        raise FileNotFoundError("lucky7ven.db가 없습니다.")

    conn = sqlite3.connect(DB)
    initialize(conn)

    items = load_keywords(conn)

    if not items:
        print("수집할 키워드가 없습니다.")
        conn.close()
        return

    print(f"수집 대상: {len(items)}개")

    pytrends = TrendReq(
        hl="ko-KR",
        tz=540,
        timeout=(10, 25),
        retries=1,
        backoff_factor=1
    )

    records = []
    batch_size = 5

    for start in range(0, len(items), batch_size):
        batch = items[start:start + batch_size]
        keywords = list(dict.fromkeys(x[2] for x in batch))

        if not keywords:
            continue

        print(f"\n진행: {start + 1}/{len(items)}")

        try:
            pytrends.build_payload(
                keywords,
                cat=0,
                timeframe="today 3-m",
                geo="KR",
                gprop=""
            )

            data = pytrends.interest_over_time()

            if data.empty:
                print("검색 관심도 데이터 없음")
                continue

            for age, category, keyword in batch:
                score = None

                if keyword in data.columns:
                    values = data[keyword].dropna()
                    if not values.empty:
                        score = int(values.mean())

                records.append((
                    age, category, keyword,
                    score, "Google Trends"
                ))

            time.sleep(2)

        except Exception as e:
            print("수집 오류:", str(e))
            print("다음 묶음으로 진행합니다.")
            time.sleep(5)

    if records:
        conn.executemany("""
            INSERT INTO trend_records (
                age_group, category, keyword,
                interest_score, source
            ) VALUES (?, ?, ?, ?, ?)
        """, records)

        conn.commit()

        df = pd.DataFrame(
            records,
            columns=[
                "age_group", "category", "keyword",
                "interest_score", "source"
            ]
        )

        filename = datetime.now().strftime(
            "trends_%Y%m%d_%H%M%S.csv"
        )

        df.to_csv(
            OUTPUT / filename,
            index=False,
            encoding="utf-8-sig"
        )

        print("\n트렌드 수집 완료")
        print("저장 건수:", len(records))
        print("저장 위치:", OUTPUT / filename)
    else:
        print("저장할 데이터가 없습니다.")

    conn.close()


if __name__ == "__main__":
    collect_trends()
