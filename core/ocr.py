"""
core/ocr.py — Apple Vision API를 이용한 OCR 텍스트 추출

macOS 전용. pyobjc-framework-Vision 필요.
한국어/영어 혼용 텍스트 모두 지원.
"""

from __future__ import annotations
import os
from pathlib import Path


def extract_text(image_path: str | Path) -> str:
    """
    이미지 파일에서 텍스트를 추출한다.

    Args:
        image_path: 이미지 파일 경로 (PNG, JPG 등)

    Returns:
        추출된 텍스트 문자열. 텍스트가 없으면 빈 문자열.

    Raises:
        FileNotFoundError: 이미지 파일이 없을 때
        RuntimeError: OCR 처리 중 오류 발생 시
    """
    image_path = Path(image_path)
    if not image_path.exists():
        raise FileNotFoundError(f"이미지 파일을 찾을 수 없습니다: {image_path}")

    try:
        import Vision
        import Cocoa
        import objc
    except ImportError:
        raise RuntimeError(
            "pyobjc-framework-Vision 패키지가 필요합니다.\n"
            "pip install pyobjc-framework-Vision pyobjc-framework-Cocoa"
        )

    abs_path = str(image_path.resolve())
    url = Cocoa.NSURL.fileURLWithPath_(abs_path)

    request = Vision.VNRecognizeTextRequest.alloc().init()
    request.setRecognitionLevel_(Vision.VNRequestTextRecognitionLevelAccurate)
    request.setRecognitionLanguages_(["ko-KR", "en-US"])
    request.setUsesLanguageCorrection_(True)

    handler = Vision.VNImageRequestHandler.alloc().initWithURL_options_(url, {})

    success, error = handler.performRequests_error_([request], None)
    if not success:
        raise RuntimeError(f"Vision OCR 실패: {error}")

    observations = request.results()
    if not observations:
        return ""

    lines = []
    for obs in observations:
        candidate = obs.topCandidates_(1)
        if candidate:
            lines.append(candidate[0].string())

    return "\n".join(lines)
