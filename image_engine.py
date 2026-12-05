
import os
import base64
from pathlib import Path
from datetime import datetime

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

MODEL = "gpt-image-2.5-sunburst"
OUTPUT = Path("outputs/images")
OUTPUT.mkdir(parents=True, exist_ok=True)

client = OpenAI()


def generate_image(prompt, size="1536x1024"):

    print("\nLucky7ven AI 이미지 생성 시작")
    print("모델:", MODEL)
    print("이미지 크기:", size)

    result = client.images.generate(
        model=MODEL,
        prompt=prompt,
        size=size,
        quality="low",
        n=1
    )

    image_data = result.data[0].b64_json

    if not image_data:
        raise RuntimeError("이미지 데이터가 반환되지 않았습니다.")

    image_bytes = base64.b64decode(image_data)

    filename = datetime.now().strftime(
        "lucky7ven_%Y%m%d_%H%M%S.png"
    )

    filepath = OUTPUT / filename

    filepath.write_bytes(image_bytes)

    print("\n이미지 생성 성공!")
    print("저장 위치:", filepath.resolve())

    return filepath


def main():

    print("""
====================================
       LUCKY7VEN IMAGE ENGINE
====================================
1. 블로그 이미지
2. 유튜브 썸네일 배경
3. 쇼츠 이미지
4. 카드뉴스 배경
0. 종료
""")

    choice = input("작업 선택: ")

    if choice == "0":
        return

    formats = {
        "1": ("1536x1024", "블로그용 가로 이미지"),
        "2": ("1536x1024", "유튜브 썸네일용 이미지"),
        "3": ("1024x1536", "쇼츠용 세로 이미지"),
        "4": ("1024x1536", "카드뉴스용 세로 이미지")
    }

    if choice not in formats:
        print("잘못된 선택입니다.")
        return

    size, purpose = formats[choice]

    topic = input("이미지 주제: ").strip()

    if not topic:
        print("주제를 입력하세요.")
        return

    prompt = f"""
Create an original, commercially oriented editorial visual.

Purpose: {purpose}
Topic: {topic}

Requirements:
- Entirely original visual concept.
- Professional Korean digital media design.
- High visual quality.
- Clear composition and strong focal point.
- No copyrighted characters or logos.
- No copied photographs or existing artwork.
- No watermark.
- Avoid unnecessary text and lettering.
- Suitable for an original content brand called Lucky7ven.
"""

    try:
        generate_image(prompt, size)
    except Exception as error:
        print("\n이미지 생성 실패:", error)


if __name__ == "__main__":
    main()
