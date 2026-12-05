import os
from dotenv import load_dotenv
from openai import OpenAI

# 환경변수 불러오기
load_dotenv()

# API Key 확인
if not os.getenv("OPENAI_API_KEY"):
    raise ValueError("API KEY가 설정되지 않았습니다. .env 파일을 확인하세요.")

# GPT 연결
client = OpenAI()

try:
    response = client.responses.create(
        model="gpt-6-luna",
        input="안녕하세요. Lucky7ven AI 자동화 시스템 연결 테스트입니다. 한국어로 답변해주세요."
    )

    print("\n================================")
    print("OPENAI API CONNECTION SUCCESS")
    print("================================")
    print(response.output_text)

except Exception as e:
    print("API 연결 실패:", str(e))