
import sqlite3
from pathlib import Path

DB = Path("lucky7ven.db")


def get_selection(items, title):
    print(f"\n===== {title} =====")

    for i, item in enumerate(items, 1):
        print(f"{i}. {item}")

    while True:
        try:
            choice = int(input("\n번호 선택: "))
            if 1 <= choice <= len(items):
                return items[choice - 1]
        except ValueError:
            pass

        print("올바른 번호를 입력하세요.")


def main():
    if not DB.exists():
        print("데이터베이스가 없습니다. setup_database.py를 먼저 실행하세요.")
        return

    conn = sqlite3.connect(DB)
    conn.execute("PRAGMA foreign_keys = ON")
    cur = conn.cursor()

    ages = [
        row[0] for row in cur.execute(
            "SELECT name FROM age_groups ORDER BY id"
        )
    ]

    age = get_selection(ages, "연령대 선택")

    age_id = cur.execute(
        "SELECT id FROM age_groups WHERE name = ?",
        (age,)
    ).fetchone()[0]

    categories = [
        row[0] for row in cur.execute(
            "SELECT name FROM categories WHERE age_group_id = ? ORDER BY id",
            (age_id,)
        )
    ]

    category = get_selection(categories, "카테고리 선택")

    category_id = cur.execute(
        """SELECT id FROM categories
           WHERE age_group_id = ? AND name = ?""",
        (age_id, category)
    ).fetchone()[0]

    topics = [
        row[0] for row in cur.execute(
            "SELECT name FROM subtopics WHERE category_id = ? ORDER BY id",
            (category_id,)
        )
    ]

    topic = get_selection(topics, "세부 주제 선택")

    platforms = [
        "네이버 블로그",
        "유튜브",
        "인스타그램",
        "틱톡"
    ]

    platform = get_selection(platforms, "게시 플랫폼 선택")

    cur.execute(
        """INSERT INTO content_jobs
        (age_group, category, topic, platform, status)
        VALUES (?, ?, ?, ?, 'pending')""",
        (age, category, topic, platform)
    )

    job_id = cur.lastrowid
    conn.commit()
    conn.close()

    print("\n================================")
    print("LUCKY7VEN CONTENT JOB CREATED")
    print("================================")
    print("작업번호:", job_id)
    print("연령대:", age)
    print("카테고리:", category)
    print("주제:", topic)
    print("플랫폼:", platform)
    print("상태: pending")
    print("================================")


if __name__ == "__main__":
    main()
