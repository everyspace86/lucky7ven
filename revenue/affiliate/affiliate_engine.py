
import sqlite3
from pathlib import Path
from datetime import datetime
import re

BASE_DIR = Path(__file__).resolve().parents[2]
DB_PATH = BASE_DIR / "revenue" / "revenue.db"
OUTPUT_DIR = BASE_DIR / "content" / "affiliate"

def slug(text):
    text = re.sub(r"[^\w가-힣-]", "-", text)
    return re.sub(r"-+", "-", text).strip("-")[:60]

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS affiliate_products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT NOT NULL,
            affiliate_platform TEXT,
            affiliate_url TEXT,
            commission_rate REAL DEFAULT 0,
            status TEXT DEFAULT 'research'
        )
    """)
    return conn

def add_product(conn):
    print("\n===== 상품 등록 =====")
    name = input("상품명: ").strip()
    if not name:
        print("상품명은 필수입니다.")
        return

    url = input("본인의 제휴 링크 (없으면 Enter): ").strip()
    rate_text = input("수수료율 % (모르면 0): ").strip() or "0"

    try:
        rate = float(rate_text)
        if rate < 0 or rate > 100:
            raise ValueError
    except ValueError:
        print("수수료율은 0~100 사이 숫자로 입력하세요.")
        return

    conn.execute("""
        INSERT INTO affiliate_products
        (product_name, affiliate_platform, affiliate_url,
         commission_rate, status)
        VALUES (?, ?, ?, ?, ?)
    """, (name, "Coupang Partners", url, rate, "registered"))

    conn.commit()
    print("상품 등록 완료!")

def list_products(conn):
    rows = conn.execute("""
        SELECT id, product_name, affiliate_url,
               commission_rate, status
        FROM affiliate_products
        ORDER BY id DESC
    """).fetchall()

    print("\n===== 등록 상품 목록 =====")
    if not rows:
        print("등록된 상품이 없습니다.")
        return

    for row in rows:
        print(
            f"ID:{row[0]} | 상품:{row[1]} | "
            f"수수료:{row[3]}% | 상태:{row[4]}"
        )
        if row[2]:
            print("링크:", row[2])

def create_article(conn):
    product_id = input("원고를 만들 상품 ID: ").strip()

    if not product_id.isdigit():
        print("상품 ID를 숫자로 입력하세요.")
        return

    row = conn.execute("""
        SELECT product_name, affiliate_url
        FROM affiliate_products WHERE id=?
    """, (int(product_id),)).fetchone()

    if not row:
        print("상품을 찾을 수 없습니다.")
        return

    name, url = row
    purpose = input("주요 사용 목적 또는 독자층: ").strip()
    points = input("확인된 특징 (직접 입력): ").strip()

    if not purpose:
        purpose = "일반적인 상품 정보 확인"

    if not points:
        points = "공식 상품 페이지에서 실제 사양을 확인해야 합니다."

    article = f"""# {name} 알아보기

## 어떤 상품인가요?

{name}에 대해 알아보는 상품 정보 초안입니다.

## 어떤 점을 확인해야 할까요?

이 상품을 {purpose} 목적으로 고려한다면 다음 사항을 확인하세요.

- 상품의 실제 사양
- 가격과 배송 조건
- 보증 및 반품 조건
- 실제 사용자 후기
- 다른 제품과의 차이점

## 확인된 상품 특징

{points}

## 구매 전 확인 사항

가격, 재고, 옵션 및 상품 구성은 변경될 수 있으므로
구매 전에 판매 페이지의 최신 정보를 확인하세요.

## 상품 정보

{url if url else "제휴 링크 미등록: 링크 등록 후 게시하세요."}

---

**경제적 이해관계 고지**

이 글에는 제휴 마케팅 링크가 포함될 수 있으며,
링크를 통한 구매가 발생하면 운영자에게 수수료가 지급될 수 있습니다.

본 원고는 게시 전 상품 정보와 제휴 고지 내용을 검토해야 하는 초안입니다.
"""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    filename = (
        datetime.now().strftime("%Y%m%d_%H%M%S")
        + "_" + slug(name) + ".md"
    )
    path = OUTPUT_DIR / filename
    path.write_text(article, encoding="utf-8")

    print("\n원고 생성 완료!")
    print("저장 위치:", path)

def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    conn = connect()

    while True:
        print("\n================================")
        print("LUCKY7VEN AFFILIATE ENGINE")
        print("================================")
        print("1. 상품 등록")
        print("2. 상품 목록")
        print("3. 제휴 콘텐츠 생성")
        print("0. 종료")

        choice = input("선택: ").strip()

        if choice == "1":
            add_product(conn)
        elif choice == "2":
            list_products(conn)
        elif choice == "3":
            create_article(conn)
        elif choice == "0":
            break
        else:
            print("잘못된 선택입니다.")

    conn.close()
    print("Affiliate Engine 종료")

if __name__ == "__main__":
    main()
