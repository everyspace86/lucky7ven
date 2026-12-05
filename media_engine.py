
import os
import subprocess
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

BASE = "content"
FONT_PATH = "C:/Windows/Fonts/malgun.ttf"

TOPIC = {
    "title": "시간을 관리하는 작은 습관",
    "category": "자기계발",
    "age": "30대",
    "slides": [
        ("01. 시간 관리의 시작",
         "하루를 시작하기 전 오늘 해야 할 일을 정리하세요."),
        ("02. 우선순위 정하기",
         "가장 중요한 일부터 처리하는 습관을 만드세요."),
        ("03. 집중 시간 확보",
         "25분 집중하고 5분 휴식하는 방법을 활용하세요."),
        ("04. 불필요한 시간 줄이기",
         "반복적인 업무와 불필요한 알림을 줄여보세요."),
        ("05. 꾸준함이 핵심",
         "작은 습관을 매일 반복하면 큰 변화를 만들 수 있습니다.")
    ]
}

def font(size):
    return ImageFont.truetype(FONT_PATH, size)

def wrap_text(draw, text, selected_font, max_width):
    lines = []
    current = ""

    for char in text:
        test = current + char
        if draw.textbbox((0, 0), test, font=selected_font)[2] > max_width:
            lines.append(current)
            current = char
        else:
            current = test

    if current:
        lines.append(current)

    return lines

def make_image(title, description, path, vertical=False):

    size = (1080, 1920) if vertical else (1080, 1080)
    w, h = size

    img = Image.new("RGB", size, "#101B35")
    draw = ImageDraw.Draw(img)

    draw.rounded_rectangle(
        (35, 35, w-35, h-35),
        radius=35,
        outline="#42D9FF",
        width=4
    )

    draw.text(
        (75, 100),
        "LUCKY7VEN",
        font=font(42),
        fill="#42D9FF"
    )

    draw.text(
        (75, 230),
        TOPIC["category"] + " | " + TOPIC["age"],
        font=font(32),
        fill="#FFD166"
    )

    title_font = font(65 if vertical else 55)
    desc_font = font(39 if vertical else 32)

    y = 600 if vertical else 390

    for line in wrap_text(draw, title, title_font, 850):
        draw.text((75, y), line, font=title_font, fill="white")
        y += 105 if vertical else 85

    y += 90

    for line in wrap_text(draw, description, desc_font, 850):
        draw.text((75, y), line, font=desc_font, fill="#DCE7F5")
        y += 65 if vertical else 55

    draw.text(
        (75, h-130),
        "YOUR DAILY CONTENT PARTNER",
        font=font(25),
        fill="#42D9FF"
    )

    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path, quality=95)


def create_content():

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    square_files = []
    vertical_files = []

    for i, (title, description) in enumerate(TOPIC["slides"], 1):

        square = f"{BASE}/cardnews/{stamp}_card_{i}.png"
        vertical = f"{BASE}/shorts/{stamp}_slide_{i}.png"

        make_image(title, description, square)
        make_image(title, description, vertical, True)

        square_files.append(square)
        vertical_files.append(vertical)

        print("[카드뉴스 생성]", square)

    return stamp, vertical_files


def create_video(stamp, images):

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

    output = f"{BASE}/shorts/{stamp}_shorts.mp4"
    list_file = f"{BASE}/shorts/{stamp}_list.txt"

    with open(list_file, "w", encoding="utf-8") as f:
        for path in images:
            absolute = os.path.abspath(path).replace("\\", "/")
            f.write(f"file '{absolute}'\n")
            f.write("duration 3\n")

        last = os.path.abspath(images[-1]).replace("\\", "/")
        f.write(f"file '{last}'\n")

    command = [
        ffmpeg,
        "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", list_file,
        "-vf", "fps=30,scale=1080:1920,format=yuv420p",
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-t", "15",
        "-movflags", "+faststart",
        output
    ]

    subprocess.run(command, check=True)

    print("[영상 생성 완료]", output)


if __name__ == "__main__":

    stamp, images = create_content()
    create_video(stamp, images)

    print("\nLucky7ven 미디어 제작 완료!")
