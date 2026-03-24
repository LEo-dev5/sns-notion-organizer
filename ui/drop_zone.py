"""
ui/drop_zone.py — 이미지 드래그앤드롭 위젯
"""

from __future__ import annotations
from pathlib import Path

from PyQt6.QtWidgets import QLabel
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QDragEnterEvent, QDropEvent


SUPPORTED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp", ".tiff", ".heic", ".webp"}


class DropZone(QLabel):
    """이미지 파일을 드래그앤드롭으로 받는 위젯."""

    files_dropped = pyqtSignal(list)  # list[str] 이미지 경로 목록

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setText("이미지를 여기에 드래그하세요\n\n(여러 장 동시 가능)")
        self.setMinimumSize(400, 200)
        self._apply_style(hover=False)

    def _apply_style(self, hover: bool):
        border_color = "#4A90D9" if hover else "#AAAAAA"
        bg_color = "#EAF3FB" if hover else "#F8F8F8"
        self.setStyleSheet(f"""
            QLabel {{
                border: 2px dashed {border_color};
                border-radius: 12px;
                background-color: {bg_color};
                color: #555555;
                font-size: 15px;
                padding: 20px;
            }}
        """)

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            paths = [u.toLocalFile() for u in event.mimeData().urls()]
            if any(Path(p).suffix.lower() in SUPPORTED_EXTENSIONS for p in paths):
                event.acceptProposedAction()
                self._apply_style(hover=True)
                return
        event.ignore()

    def dragLeaveEvent(self, event):
        self._apply_style(hover=False)

    def dropEvent(self, event: QDropEvent):
        self._apply_style(hover=False)
        paths = [u.toLocalFile() for u in event.mimeData().urls()]
        image_paths = [
            p for p in paths
            if Path(p).suffix.lower() in SUPPORTED_EXTENSIONS
        ]
        if image_paths:
            self.files_dropped.emit(image_paths)
