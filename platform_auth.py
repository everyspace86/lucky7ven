
import os
from dotenv import load_dotenv

load_dotenv()

PLATFORMS = {
    "Instagram": [
        "META_ACCESS_TOKEN",
        "META_ACCOUNT_ID",
        "META_APP_ID",
        "META_APP_SECRET"
    ],
    "YouTube": [
        "YOUTUBE_CLIENT_SECRETS"
    ]
}


def check_platform(name, keys):

    print(f"\n[{name}]")

    missing = []

    for key in keys:
        value = os.getenv(key)

        if not value:
            missing.append(key)
            print(f"  {key}: 미설정")
        elif key == "YOUTUBE_CLIENT_SECRETS":
            print(f"  {key}: 설정값 확인")
        else:
            print(f"  {key}: 설정됨")

    if missing:
        print("상태: 인증 준비 필요")
    else:
        print("상태: 인증정보 입력 완료")

    return not missing


def main():

    print("=" * 40)
    print("LUCKY7VEN PLATFORM AUTH MANAGER")
    print("=" * 40)

    for name, keys in PLATFORMS.items():
        check_platform(name, keys)

    print("\n주의: 인증정보 입력 여부만 확인합니다.")
    print("실제 API 인증 및 게시 성공을 의미하지 않습니다.")


if __name__ == "__main__":
    main()
