
from PIL import Image, ImageDraw, ImageFont
import os
import textwrap

BASE = "content/images"

FONT_PATHS = [
    "C:/Windows/Fonts/malgun.ttf",
    "C:/Windows/Fonts/gulim.ttc"
]

def get_font(size):
    for path in FONT_PATHS:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def create_card(title, description, category, output, size):

    width, height = size

    image = Image.new("RGB", size, "#101B35")
    draw = ImageDraw.Draw(image)

    # 배경 장식
    draw.rounded_rectangle(
        (30, 30, width-30, height-30),
        radius=35,
        outline="#42D9FF",
        width=3
    )

    draw.text(
        (60, 70),
        "LUCKY7VEN",
        font=get_font(35),
        fill="#42D9FF"
    )

    draw.text(
        (60, 180),
        category,
        font=get_font(30),
        fill="#FFD166"
    )

    # 제목
    lines = textwrap.wrap(title, width=15)

    y = 270

    for line in lines:
        draw.text(
            (60, y),
            line,
            font=get_font(55),
            fill="white"
        )
        y += 85

    # 설명
    desc_lines = textwrap.wrap(description, width=22)

    y += 60

    for line in desc_lines:
        draw.text(
            (60, y),
            line,
            font=get_font(28),
            fill="#DCE7F5"
        )
        y += 48

    draw.text(
        (60, height-100),
        "YOUR DAILY CONTENT PARTNER",
        font=get_font(22),
        fill="#42D9FF"
    )

    os.makedirs(os.path.dirname(output), exist_ok=True)
    image.save(output, quality=95)

    print("[완료]", output)


if __name__ == "__main__":

    create_card(
        title="시간을 관리하는 작은 습관",
        description="오늘 해야 할 일 중 가장 중요한 한 가지부터 시작해 보세요.",
        category="자기계발",
        output=f"{BASE}/instagram/sample.png",
        size=(1080, 1080)
    )

    create_card(
        title="오늘의 유용한 정보",
        description="일상에서 활용할 수 있는 실용적인 정보를 소개합니다.",
        category="생활정보",
        output=f"{BASE}/blog/sample.png",
        size=(1200, 800)
    )

    create_card(
        title="이것만 기억하세요!",
        description="핵심 정보만 빠르게 확인해 보세요.",
        category="오늘의 팁",
        output=f"{BASE}/youtube/sample.png",
        size=(1080, 1920)
    )

    print("\nLucky7ven 이미지 제작 완료!")
