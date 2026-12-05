
import sqlite3
import random
import re
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parents[2]
DB_PATH = BASE_DIR / "revenue" / "revenue.db"
OUTPUT_DIR = BASE_DIR / "content" / "naver_blog"

# 연령별 콘텐츠 카테고리
CATEGORIES = {
    "10대": ["진로와 공부", "게임과 e스포츠", "패션과 뷰티", "스마트폰과 IT", "취미와 자기계발"],
    "20대": ["취업과 커리어", "재테크 기초", "여행과 맛집", "패션과 라이프스타일", "IT와 AI"],
    "30대": ["직장생활과 이직", "재테크와 절약", "육아와 가족", "건강과 운동", "생활정보와 가전"],
    "40대": ["노후 준비와 자산관리", "건강관리", "자녀교육", "주거와 부동산 기초", "직장과 경력관리"],
    "50대": ["은퇴 준비", "건강과 생활습관", "연금과 절세 기초", "여행과 취미", "재취업과 창업"],
    "60대": ["건강한 생활", "연금과 복지제도", "국내여행", "디지털 기기 활용", "취미와 여가"]
}

# 무료 템플릿 방식의 초안 생성
# 사실 확인이 필요한 정보는 임의로 단정하지 않도록 안내문 포함
def make_slug(text):
    text = re.sub(r"[^\w가-힣-]", "-", text)
    return re.sub(r"-+", "-", text).strip("-")[:60]


def make_article(age, category, topic):
    title = f"{topic} 알아보기: {age}에게 필요한 핵심 정보"

    sections = [
        ("먼저 알아볼 내용", 
         f"{topic}을 이해하려면 먼저 기본 개념과 현재 자신의 상황을 확인하는 것이 중요합니다. "
         "무엇이 필요한지 정리한 뒤 정보를 비교해 보세요."),
        ("핵심적으로 확인할 사항",
         f"{category} 관점에서 {topic}을 살펴볼 때는 비용, 시간, 활용 목적, 개인별 조건을 함께 고려해야 합니다. "
         "한 가지 정보만으로 결론을 내리지 말고 여러 자료를 비교하는 것이 좋습니다."),
        ("실제로 적용하는 방법",
         "첫째, 현재 상황과 목표를 적어 봅니다.\n"
         "둘째, 신뢰할 수 있는 공식 자료를 확인합니다.\n"
         "셋째, 선택지별 장단점과 비용을 비교합니다.\n"
         "넷째, 작은 범위에서 먼저 실행하고 결과를 점검합니다."),
        ("주의할 점",
         "정책, 가격, 지원 조건, 제품 사양 등은 변경될 수 있습니다. "
         "게시 전에 관련 기관이나 서비스의 최신 공식 안내를 확인해야 합니다."),
        ("마무리",
         f"{topic}은 개인의 상황에 따라 적합한 방법이 달라질 수 있습니다. "
         "기본 정보를 확인하고 자신의 목적에 맞는 선택지를 비교해 보시기 바랍니다.")
    ]

    body = [
        f"# {title}",
        "",
        f"> 대상 독자: {age} | 분야: {category}",
        "",
        f"이번 글에서는 **{topic}**에 관해 기본적으로 확인할 사항을 정리합니다.",
        ""
    ]

    for heading, paragraph in sections:
        body.extend([f"## {heading}", "", paragraph, ""])

    body.extend([
        "## 참고 및 확인 사항",
        "",
        "- 게시 전에 공식 자료와 최신 정보를 확인하세요.",
        "- 통계나 금액을 사용할 경우 출처와 기준일을 표시하세요.",
        "- 건강·금융·법률 관련 내용은 전문가 및 공식 기관의 안내를 확인하세요.",
        "",
        "## 검색 태그",
        "",
        f"#{age.replace('대', '대')} #{make_slug(category)} #{make_slug(topic)} #Lucky7ven",
        "",
        "---",
        "본 콘텐츠는 정보 제공을 위한 초안이며, 게시 전 사실관계와 출처를 검토해야 합니다."
    ])

    return title, "\n".join(body)


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS content_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            age_group TEXT,
            category TEXT,
            content_type TEXT,
            target_platform TEXT,
            file_path TEXT,
            status TEXT DEFAULT 'draft',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    print("\n===== LUCKY7VEN NAVER BLOG ENGINE =====")
    print("연령대를 선택하세요.")
    ages = list(CATEGORIES.keys())

    for i, age in enumerate(ages, 1):
        print(f"{i}. {age}")

    choice = input("번호 입력 (기본값 3): ").strip() or "3"

    if not choice.isdigit() or not 1 <= int(choice) <= len(ages):
        print("잘못된 선택입니다.")
        conn.close()
        return

    age = ages[int(choice) - 1]
    categories = CATEGORIES[age]

    print(f"\n[{age}] 카테고리")
    for i, category in enumerate(categories, 1):
        print(f"{i}. {category}")

    category_choice = input("카테고리 번호 (기본값 1): ").strip() or "1"

    if not category_choice.isdigit() or not 1 <= int(category_choice) <= len(categories):
        print("잘못된 선택입니다.")
        conn.close()
        return

    category = categories[int(category_choice) - 1]
    topic = input("작성할 세부 주제 입력: ").strip()

    if not topic:
        topic = random.choice([
            f"{category} 시작하기",
            f"{category} 핵심 정보 정리",
            f"{category} 초보자가 알아야 할 사항"
        ])

    title, article = make_article(age, category, topic)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{timestamp}_{make_slug(topic)}.md"
    filepath = OUTPUT_DIR / filename

    filepath.write_text(article, encoding="utf-8")

    cur.execute("""
        INSERT INTO content_items
        (title, age_group, category, content_type,
         target_platform, file_path, status)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        title, age, category, "blog",
        "Naver Blog", str(filepath), "draft"
    ))

    conn.commit()
    content_id = cur.lastrowid
    conn.close()

    print("\n===== CONTENT CREATED =====")
    print("콘텐츠 ID:", content_id)
    print("제목:", title)
    print("연령:", age)
    print("카테고리:", category)
    print("파일:", filepath)
    print("상태: draft")
    print("\n콘텐츠 생성 완료!")


if __name__ == "__main__":
    main()
