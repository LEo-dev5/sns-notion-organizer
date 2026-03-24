"""
setup_notion.py — 노션 'SNS 글귀 모음' DB 자동 생성 스크립트

실행 전 .env에 NOTION_API_KEY 입력 필수.
생성된 DB ID는 .env의 NOTION_DATABASE_ID에 자동 기록된다.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv, set_key

ENV_PATH = Path(__file__).parent / ".env"


def get_notion_key() -> str:
    load_dotenv(dotenv_path=ENV_PATH)
    key = os.getenv("NOTION_API_KEY", "").strip()
    if not key:
        print("❌ .env 파일에 NOTION_API_KEY가 없습니다.")
        print("   PRD 13번 Step 1~2를 따라 토큰을 발급하고 .env에 입력해주세요.")
        sys.exit(1)
    return key


def find_workspace_page(client) -> str:
    """워크스페이스 최상위 페이지 ID를 검색한다."""
    results = client.search(filter={"property": "object", "value": "page"})
    pages = results.get("results", [])
    if not pages:
        print("❌ 워크스페이스에 접근 가능한 페이지가 없습니다.")
        print("   Integration에 워크스페이스 접근 권한이 있는지 확인해주세요.")
        sys.exit(1)
    return pages[0]["id"]


def create_database(client, parent_page_id: str) -> str:
    """'SNS 글귀 모음' DB를 생성하고 DB ID를 반환한다."""
    db = client.databases.create(
        parent={"type": "page_id", "page_id": parent_page_id},
        title=[{"type": "text", "text": {"content": "SNS 글귀 모음"}}],
        properties={
            "제목": {"title": {}},
            "날짜": {"date": {}},
            "분야": {
                "select": {
                    "options": [
                        {"name": "취업", "color": "blue"},
                        {"name": "개발", "color": "green"},
                        {"name": "투자", "color": "yellow"},
                        {"name": "자기계발", "color": "purple"},
                        {"name": "관계", "color": "pink"},
                        {"name": "건강", "color": "orange"},
                        {"name": "기타", "color": "gray"},
                    ]
                }
            },
            "태그": {"multi_select": {"options": []}},
            "원문 텍스트": {"rich_text": {}},
            "요약": {"rich_text": {}},
        },
    )
    return db["id"]


def save_database_id(db_id: str):
    """생성된 DB ID를 .env 파일에 기록한다."""
    if not ENV_PATH.exists():
        ENV_PATH.write_text("")
    set_key(str(ENV_PATH), "NOTION_DATABASE_ID", db_id)


def main():
    try:
        from notion_client import Client
    except ImportError:
        print("❌ notion-client 패키지가 없습니다. 아래 명령어로 설치해주세요:")
        print("   pip install notion-client")
        sys.exit(1)

    notion_key = get_notion_key()
    client = Client(auth=notion_key)

    print("🔍 워크스페이스 페이지 검색 중...")
    parent_page_id = find_workspace_page(client)
    print(f"   부모 페이지 ID: {parent_page_id}")

    print("📦 'SNS 글귀 모음' 데이터베이스 생성 중...")
    db_id = create_database(client, parent_page_id)
    print(f"   DB ID: {db_id}")

    save_database_id(db_id)
    print(f"✅ .env에 NOTION_DATABASE_ID 저장 완료!")
    print()
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("⚠️  마지막 단계 (수동 필요)")
    print("   노션에서 'SNS 글귀 모음' DB 페이지로 이동 후")
    print("   우측 상단 '...' → Connections → Integration 연결")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")


if __name__ == "__main__":
    main()
