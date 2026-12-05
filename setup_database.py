
import sqlite3
from pathlib import Path

DB_PATH = Path("lucky7ven.db")

DATA = {
    "10대": {
        "게임·e스포츠": ["PC게임", "모바일게임", "게임공략"],
        "아이돌·K-POP": ["아이돌뉴스", "음악추천", "팬덤문화"],
        "패션·뷰티": ["교복코디", "스킨케어", "헤어스타일"],
        "공부·시험": ["공부법", "시험준비", "시간관리"],
        "AI·IT": ["AI 활용", "코딩입문", "디지털기기"],
        "운동·스포츠": ["축구", "농구", "홈트레이닝"],
        "웹툰·애니": ["웹툰추천", "애니리뷰", "캐릭터분석"],
        "진로·직업": ["직업탐색", "진로설계", "진학정보"],
        "취미·DIY": ["그림", "사진", "만들기"],
        "학교생활·일상": ["학교생활", "친구관계", "생활정보"]
    },
    "20대": {
        "재테크·금융": ["저축", "ETF기초", "신용관리"],
        "취업·커리어": ["이력서", "면접", "이직"],
        "IT·AI": ["생성형AI", "코딩", "업무자동화"],
        "패션·뷰티": ["남성패션", "여성패션", "피부관리"],
        "여행·해외생활": ["국내여행", "해외여행", "여행경비"],
        "연애·인간관계": ["연애소통", "대인관계", "자기이해"],
        "운동·건강": ["헬스", "러닝", "식단관리"],
        "자취·생활": ["자취요리", "생활비절약", "인테리어"],
        "자동차·모빌리티": ["중고차", "차량관리", "전기차"],
        "창업·부업": ["온라인창업", "제휴마케팅", "콘텐츠수익화"]
    },
    "30대": {
        "주식·ETF": ["주식기초", "ETF분석", "분산투자"],
        "부동산·주거": ["주택청약", "전월세", "주거비관리"],
        "직장·커리어": ["승진", "이직전략", "직무역량"],
        "AI·자동화": ["업무AI", "노코드", "생산성"],
        "결혼·육아": ["결혼준비", "육아정보", "가족생활"],
        "건강·운동": ["체력관리", "식단", "수면"],
        "자동차·생활용품": ["차량유지비", "가전제품", "제품비교"],
        "창업·사업": ["사업계획", "온라인판매", "고객관리"],
        "여행·레저": ["가족여행", "캠핑", "주말여행"],
        "보험·세금": ["보험기초", "연말정산", "재무설계"]
    },
    "40대": {
        "노후·연금": ["국민연금", "퇴직연금", "노후설계"],
        "자산관리": ["주식관리", "부동산관리", "자산배분"],
        "재취업·경력": ["경력전환", "자격증", "재취업"],
        "자녀교육": ["학습관리", "진학정보", "교육비"],
        "건강관리": ["근력운동", "식습관", "건강검진"],
        "AI·스마트기술": ["AI활용", "스마트기기", "디지털교육"],
        "세금·보험": ["절세기초", "보험점검", "세금정보"],
        "창업·소상공인": ["소규모창업", "매장운영", "온라인마케팅"],
        "주택·자동차": ["주택관리", "자동차관리", "수리정보"],
        "여행·취미": ["국내여행", "골프", "레저활동"]
    },
    "50대": {
        "은퇴·노후설계": ["은퇴준비", "생활비계획", "은퇴후생활"],
        "연금·자산관리": ["국민연금", "개인연금", "자산관리"],
        "건강·운동": ["걷기", "근력관리", "식단관리"],
        "재취업·제2직업": ["재취업", "직업교육", "자격증"],
        "부동산·상속": ["부동산관리", "상속기초", "증여기초"],
        "귀농·귀촌": ["귀농준비", "전원주택", "농촌생활"],
        "여행·문화": ["국내여행", "문화생활", "취미"],
        "가족·관계": ["부모돌봄", "자녀독립", "가족관계"],
        "디지털·AI": ["스마트폰", "AI기초", "온라인서비스"],
        "창업·부업": ["소규모창업", "온라인판매", "부업"]
    },
    "60대": {
        "건강·생활습관": ["걷기운동", "식습관", "수면관리"],
        "연금·복지": ["국민연금", "기초연금", "복지제도"],
        "노후자산": ["생활비관리", "금융사기예방", "자산관리"],
        "의료정보": ["건강검진", "병원진료준비", "의료비정보"],
        "여행·명소": ["국내여행", "관광명소", "여행준비"],
        "디지털교육": ["스마트폰", "모바일뱅킹", "보안교육"],
        "취미·문화": ["텃밭", "사진", "문화활동"],
        "귀촌·전원생활": ["귀촌정보", "주택관리", "농촌생활"],
        "가족·관계": ["손주돌봄", "가족소통", "사회관계"],
        "시니어 일자리": ["공공일자리", "재취업", "사회활동"]
    }
}


def create_database():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.executescript("""
    CREATE TABLE IF NOT EXISTS age_groups (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL
    );

    CREATE TABLE IF NOT EXISTS categories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        age_group_id INTEGER NOT NULL,
        name TEXT NOT NULL,
        UNIQUE(age_group_id, name),
        FOREIGN KEY(age_group_id) REFERENCES age_groups(id)
    );

    CREATE TABLE IF NOT EXISTS subtopics (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        category_id INTEGER NOT NULL,
        name TEXT NOT NULL,
        UNIQUE(category_id, name),
        FOREIGN KEY(category_id) REFERENCES categories(id)
    );

    CREATE TABLE IF NOT EXISTS content_jobs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        age_group TEXT NOT NULL,
        category TEXT NOT NULL,
        topic TEXT NOT NULL,
        platform TEXT NOT NULL,
        status TEXT DEFAULT 'pending',
        output_path TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    );
    """)

    cur.execute("PRAGMA foreign_keys = ON")

    for age, categories in DATA.items():
        cur.execute(
            "INSERT OR IGNORE INTO age_groups(name) VALUES (?)",
            (age,)
        )

        age_id = cur.execute(
            "SELECT id FROM age_groups WHERE name = ?",
            (age,)
        ).fetchone()[0]

        for category, topics in categories.items():
            cur.execute(
                """INSERT OR IGNORE INTO categories
                   (age_group_id, name) VALUES (?, ?)""",
                (age_id, category)
            )

            category_id = cur.execute(
                """SELECT id FROM categories
                   WHERE age_group_id = ? AND name = ?""",
                (age_id, category)
            ).fetchone()[0]

            for topic in topics:
                cur.execute(
                    """INSERT OR IGNORE INTO subtopics
                       (category_id, name) VALUES (?, ?)""",
                    (category_id, topic)
                )

    conn.commit()

    counts = {
        "연령대": cur.execute(
            "SELECT COUNT(*) FROM age_groups"
        ).fetchone()[0],
        "대분류": cur.execute(
            "SELECT COUNT(*) FROM categories"
        ).fetchone()[0],
        "세부주제": cur.execute(
            "SELECT COUNT(*) FROM subtopics"
        ).fetchone()[0]
    }

    conn.close()

    print("\nLUCKY7VEN DATABASE CREATED")
    print("DB:", DB_PATH.resolve())
    for name, count in counts.items():
        print(f"{name}: {count}개")


if __name__ == "__main__":
    create_database()
