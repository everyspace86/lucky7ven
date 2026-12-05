
import os
from google_auth_oauthlib.flow import InstalledAppFlow
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

CLIENT_FILE = "client_secrets.json"
TOKEN_FILE = "token.json"

SCOPES = [
    "https://www.googleapis.com/auth/youtube.readonly",
    "https://www.googleapis.com/auth/youtube.upload"
]

def authenticate():
    credentials = None

    if os.path.exists(TOKEN_FILE):
        credentials = Credentials.from_authorized_user_file(
            TOKEN_FILE, SCOPES
        )

    if credentials and credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())

    if not credentials or not credentials.valid:
        flow = InstalledAppFlow.from_client_secrets_file(
            CLIENT_FILE, SCOPES
        )

        credentials = flow.run_local_server(
            port=0,
            access_type="offline",
            prompt="consent"
        )

        with open(TOKEN_FILE, "w", encoding="utf-8") as f:
            f.write(credentials.to_json())

    return build("youtube", "v3", credentials=credentials)


def main():
    print("Lucky7ven YouTube 인증 시작")

    youtube = authenticate()

    response = youtube.channels().list(
        part="snippet",
        mine=True
    ).execute()

    for channel in response.get("items", []):
        print("채널명:", channel["snippet"]["title"])
        print("채널 ID:", channel["id"])

    print("인증 완료!")


if __name__ == "__main__":
    main()
