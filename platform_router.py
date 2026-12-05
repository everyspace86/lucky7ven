
import os
import json
from datetime import datetime

OUTPUT_DIR = "content/ready"

os.makedirs(OUTPUT_DIR, exist_ok=True)


def create_platform_content(title, topic, age_group, category):

    # 네이버 블로그
    blog = {
        "platform": "naver_blog",
        "title": title,
        "content": f"""
{title}

{topic}

오늘의 핵심 내용을 정리해 보겠습니다.

1. 핵심 내용
{topic}

2. 알아두면 좋은 정보
관련 정보를 확인하고 자신에게 맞게 활용해 보세요.

3. 마무리
앞으로도 유용한 정보를 꾸준히 전달하겠습니다.

#Lucky7ven #{category}
"""
    }

    # Instagram
    instagram = {
        "platform": "instagram",
        "title": title,
        "content": f"""
✨ {title}

{topic}

여러분은 어떻게 생각하시나요?

댓글로 의견을 남겨주세요!

#Lucky7ven #{category} #{age_group}
"""
    }

    # YouTube Shorts
    youtube = {
        "platform": "youtube_shorts",
        "title": title[:90],
        "content": f"""
[숏폼 영상 대본]

도입:
오늘 소개할 주제는 {title}입니다.

핵심:
{topic}

마무리:
도움이 되셨다면 구독과 좋아요 부탁드립니다.

#Shorts #Lucky7ven #{category}
"""
    }

    results = [blog, instagram, youtube]

    filename = datetime.now().strftime("%Y%m%d_%H%M%S")

    for item in results:
        platform = item["platform"]

        path = os.path.join(
            OUTPUT_DIR,
            f"{filename}_{platform}.json"
        )

        with open(path, "w", encoding="utf-8") as f:
            json.dump(item, f, ensure_ascii=False, indent=4)

        print(f"[생성 완료] {path}")

    return results


if __name__ == "__main__":

    create_platform_content(
        title="2026년 효율적인 시간 관리 방법",
        topic="시간을 효율적으로 관리하려면 우선순위를 정하고 중요한 업무부터 처리해야 합니다.",
        age_group="30대",
        category="자기계발"
    )

    print("\n플랫폼별 콘텐츠 변환 완료!")
