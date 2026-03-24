"""
core/notion_uploader.py — Notion API로 'SNS 글귀 모음' DB에 데이터 업로드
"""

from __future__ import annotations
from datetime import date


def upload(
    ai_result: dict,
    ocr_text: str,
    notion_api_key: str,
    database_id: str,
) -> str:
    """
    AI 분석 결과와 OCR 원문을 노션 DB에 저장한다.

    Args:
        ai_result: analyze()의 반환값 {"title", "summary", "category", "tags"}
        ocr_text: OCR 원문 텍스트
        notion_api_key: Notion Integration Secret
        database_id: 노션 DB ID

    Returns:
        생성된 노션 페이지 URL

    Raises:
        RuntimeError: API 호출 실패 시
    """
    try:
        from notion_client import Client
    except ImportError:
        raise RuntimeError(
            "notion-client 패키지가 필요합니다.\n"
            "pip install notion-client"
        )

    client = Client(auth=notion_api_key)

    today = date.today().isoformat()

    properties = {
        "제목": {
            "title": [{"text": {"content": ai_result.get("title", "제목 없음")}}]
        },
        "날짜": {
            "date": {"start": today}
        },
        "분야": {
            "select": {"name": ai_result.get("category", "기타")}
        },
        "태그": {
            "multi_select": [{"name": tag} for tag in ai_result.get("tags", [])]
        },
        "원문 텍스트": {
            "rich_text": [{"text": {"content": ocr_text[:2000]}}]
        },
        "요약": {
            "rich_text": [{"text": {"content": ai_result.get("summary", "")}}]
        },
    }

    try:
        page = client.pages.create(
            parent={"database_id": database_id},
            properties=properties,
        )
    except Exception as e:
        raise RuntimeError(f"노션 페이지 생성 실패: {e}")

    page_id = page["id"].replace("-", "")
    return f"https://www.notion.so/{page_id}"
