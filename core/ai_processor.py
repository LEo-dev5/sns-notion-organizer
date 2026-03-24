"""
core/ai_processor.py — Claude Haiku API로 OCR 텍스트 분석

입력: OCR 텍스트
출력: { title, summary, category, tags[] }
"""

from __future__ import annotations
import json
import re


SYSTEM_PROMPT = (
    "당신은 SNS에서 캡처한 자기개발 글귀를 정리하는 도우미입니다. "
    "주어진 텍스트를 분석하여 JSON 형식으로만 응답하세요."
)

USER_PROMPT_TEMPLATE = """\
다음 텍스트를 분석해주세요:

{ocr_text}

아래 JSON 형식으로만 응답하세요 (마크다운 코드블록 없이 JSON만):
{{
  "title": "핵심 내용을 담은 한줄 제목 (15자 이내)",
  "summary": "2~3문장으로 요약한 핵심 내용",
  "category": "취업/개발/투자/자기계발/관계/건강/기타 중 가장 적합한 1개",
  "tags": ["태그1", "태그2", "태그3"]
}}

category는 반드시 아래 7개 중 하나만 선택:
취업, 개발, 투자, 자기계발, 관계, 건강, 기타
tags는 최대 5개, 한국어로 작성"""

VALID_CATEGORIES = {"취업", "개발", "투자", "자기계발", "관계", "건강", "기타"}


def analyze(ocr_text: str, api_key: str) -> dict:
    """
    OCR 텍스트를 Claude Haiku로 분석한다.

    Args:
        ocr_text: Apple Vision으로 추출한 텍스트
        api_key: Anthropic API 키

    Returns:
        {"title": str, "summary": str, "category": str, "tags": list[str]}

    Raises:
        ValueError: 텍스트가 비어있을 때
        RuntimeError: API 호출 실패 또는 JSON 파싱 실패 시
    """
    if not ocr_text.strip():
        raise ValueError("OCR 텍스트가 비어있습니다.")

    try:
        import anthropic
    except ImportError:
        raise RuntimeError(
            "anthropic 패키지가 필요합니다.\n"
            "pip install anthropic"
        )

    client = anthropic.Anthropic(api_key=api_key)

    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=512,
        system=SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": USER_PROMPT_TEMPLATE.format(ocr_text=ocr_text),
            }
        ],
    )

    raw = message.content[0].text.strip()

    # 마크다운 코드블록 제거 (방어 처리)
    raw = re.sub(r"^```[a-z]*\n?", "", raw)
    raw = re.sub(r"\n?```$", "", raw)

    try:
        result = json.loads(raw)
    except json.JSONDecodeError as e:
        raise RuntimeError(f"AI 응답 JSON 파싱 실패: {e}\n원본 응답: {raw}")

    # category 유효성 보정
    if result.get("category") not in VALID_CATEGORIES:
        result["category"] = "기타"

    # tags 최대 5개 제한
    result["tags"] = result.get("tags", [])[:5]

    return result
