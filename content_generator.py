import os
from pathlib import Path
from datetime import datetime

from dotenv import load_dotenv
from openai import OpenAI

# 환경설정
load_dotenv()
client = OpenAI()
MODEL = "gpt-6-luna"

# 저장 폴더
OUTPUT_DIR = Path("outputs")
OUTPUT_DIR.mkdir(exist_ok=True)

def generate_content(age, category, topic, platform):

    prompt = f"""
당신은 Lucky7ven 전문 AI 콘텐츠 제작자입니다.

[콘텐츠 조건]
대상 연령: {age}
분야: {category}
주제: {topic}
게시 플랫폼: {platform}

다음 순서로 콘텐츠를 제작하세요.

1. 검색과 클릭을 유도하는 제목 5개
2. 가장 적합한 제목 1개 선정
3. 독창적이고 유익한 본문 작성
4. 소제목을 활용한 가독성 개선
5. 핵심 요약
6. 검색 최적화 키워드 10개
7. 해시태그 10개
8. 썸네일 이미지 제작 프롬프트

과장 광고, 허위 사실, 근거 없는 통계는 금지합니다.
대상 연령에 적합한 어조와 난이도를 사용하세요.
"""

    response = client.responses.create(
        model=MODEL,
        input=prompt
    )

    return response.output_text


def main():

    print("\n================================")
    print("       LUCKY7VEN AI ENGINE")
    print("================================")

    age = input("대상 연령 (예: 20대): ")
    category = input("콘텐츠 분야: ")
    topic = input("콘텐츠 주제: ")
    platform = input("게시 플랫폼: ")

    print("\nAI 콘텐츠 생성 중...\n")

    result = generate_content(
        age, category, topic, platform
    )

    filename = datetime.now().strftime(
        "content_%Y%m%d_%H%M%S.md"
    )

    filepath = OUTPUT_DIR / filename
    filepath.write_text(result, encoding="utf-8")

    print("콘텐츠 생성 완료!")
    print("저장 위치:", filepath)
    print("\n", result)


if __name__ == "__main__":
    main()