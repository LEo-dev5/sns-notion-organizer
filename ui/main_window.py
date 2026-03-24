"""
ui/main_window.py — 메인 윈도우: 드래그앤드롭 + 진행상황 패널 + 백그라운드 처리
"""

from __future__ import annotations
import webbrowser
from pathlib import Path

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QScrollArea, QFrame, QMessageBox,
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QObject
from PyQt6.QtGui import QFont

from ui.drop_zone import DropZone
from core import ocr, ai_processor, notion_uploader
from utils.config import load_config


# ── 상태 아이콘/색상 ─────────────────────────────────────────────────────────
STATUS = {
    "waiting":    ("⏸", "#888888"),
    "ocr":        ("🔍", "#2979FF"),
    "ai":         ("🤖", "#7B1FA2"),
    "uploading":  ("📤", "#E65100"),
    "done":       ("✅", "#2E7D32"),
    "error":      ("❌", "#C62828"),
}


# ── 백그라운드 워커 ──────────────────────────────────────────────────────────
class Worker(QObject):
    status_changed = pyqtSignal(str, str, str)   # (image_path, status_key, message)
    finished = pyqtSignal(str, str)              # (image_path, notion_url)
    error = pyqtSignal(str, str)                 # (image_path, error_message)

    def __init__(self, image_paths: list[str], config: dict):
        super().__init__()
        self.image_paths = image_paths
        self.config = config

    def run(self):
        for path in self.image_paths:
            try:
                self.status_changed.emit(path, "ocr", "OCR 처리 중...")
                text = ocr.extract_text(path)
                if not text.strip():
                    self.error.emit(path, "텍스트를 인식하지 못했습니다.")
                    continue

                self.status_changed.emit(path, "ai", "AI 분석 중...")
                result = ai_processor.analyze(text, self.config["anthropic_api_key"])

                self.status_changed.emit(path, "uploading", "노션 저장 중...")
                url = notion_uploader.upload(
                    result, text,
                    self.config["notion_api_key"],
                    self.config["notion_database_id"],
                )

                self.finished.emit(path, url)

            except Exception as e:
                self.error.emit(path, str(e))


class WorkerThread(QThread):
    def __init__(self, worker: Worker):
        super().__init__()
        self.worker = worker
        self.worker.moveToThread(self)

    def run(self):
        self.worker.run()


# ── 진행 행 위젯 ─────────────────────────────────────────────────────────────
class ItemRow(QFrame):
    def __init__(self, image_path: str, parent=None):
        super().__init__(parent)
        self.image_path = image_path
        self.notion_url: str | None = None

        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)

        self.icon_label = QLabel("⏸")
        self.icon_label.setFixedWidth(24)
        self.icon_label.setFont(QFont("Apple Color Emoji", 14))

        self.name_label = QLabel(Path(image_path).name)
        self.name_label.setFont(QFont(".AppleSystemUIFont", 13))

        self.status_label = QLabel("대기중")
        self.status_label.setFont(QFont(".AppleSystemUIFont", 12))
        self.status_label.setStyleSheet("color: #888888;")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignRight)

        layout.addWidget(self.icon_label)
        layout.addWidget(self.name_label, stretch=1)
        layout.addWidget(self.status_label)

        self.setStyleSheet("QFrame { border-bottom: 1px solid #EEEEEE; }")

    def update_status(self, status_key: str, message: str = ""):
        icon, color = STATUS.get(status_key, ("❓", "#000000"))
        self.icon_label.setText(icon)
        self.status_label.setText(message)
        self.status_label.setStyleSheet(f"color: {color};")

    def set_done(self, url: str):
        self.notion_url = url
        icon, color = STATUS["done"]
        self.icon_label.setText(icon)
        self.status_label.setText("완료 — 클릭하여 열기")
        self.status_label.setStyleSheet(
            f"color: {color}; text-decoration: underline; cursor: pointer;"
        )
        self.status_label.mousePressEvent = lambda _: webbrowser.open(url)

    def set_error(self, message: str):
        icon, color = STATUS["error"]
        self.icon_label.setText(icon)
        self.status_label.setText(f"실패: {message}")
        self.status_label.setStyleSheet(f"color: {color};")


# ── 메인 윈도우 ──────────────────────────────────────────────────────────────
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SNS 글귀 노션 정리기")
        self.setMinimumWidth(520)
        self.config: dict | None = None
        self._item_rows: dict[str, ItemRow] = {}
        self._thread: WorkerThread | None = None

        self._build_ui()
        self._load_config()

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(12)

        # 타이틀
        title = QLabel("SNS 글귀 노션 정리기")
        title.setFont(QFont(".AppleSystemUIFont", 17, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(title)

        # 드롭존
        self.drop_zone = DropZone()
        self.drop_zone.files_dropped.connect(self._on_files_dropped)
        root.addWidget(self.drop_zone)

        # 진행상황 레이블
        progress_label = QLabel("진행 상황")
        progress_label.setFont(QFont(".AppleSystemUIFont", 13, QFont.Weight.Bold))
        root.addWidget(progress_label)

        # 스크롤 영역
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setMinimumHeight(180)
        scroll_widget = QWidget()
        self.list_layout = QVBoxLayout(scroll_widget)
        self.list_layout.setContentsMargins(0, 0, 0, 0)
        self.list_layout.setSpacing(0)
        self.list_layout.addStretch()
        scroll.setWidget(scroll_widget)
        root.addWidget(scroll)

        # 버튼 행
        btn_row = QHBoxLayout()
        self.config_btn = QPushButton("⚙️ 설정")
        self.config_btn.clicked.connect(self._show_config_info)
        clear_btn = QPushButton("🗑️ 초기화")
        clear_btn.clicked.connect(self._clear_list)
        btn_row.addWidget(self.config_btn)
        btn_row.addStretch()
        btn_row.addWidget(clear_btn)
        root.addLayout(btn_row)

    def _load_config(self):
        try:
            self.config = load_config()
        except ValueError as e:
            self.drop_zone.setText(
                "⚠️ .env 설정이 필요합니다\n\n"
                ".env 파일에 API 키를 입력하고 앱을 재시작해주세요."
            )
            self.drop_zone.setEnabled(False)

    def _show_config_info(self):
        QMessageBox.information(
            self,
            "설정 안내",
            ".env 파일에 아래 3개 키를 입력해주세요:\n\n"
            "ANTHROPIC_API_KEY=sk-ant-...\n"
            "NOTION_API_KEY=secret_...\n"
            "NOTION_DATABASE_ID=...\n\n"
            "변경 후 앱을 재시작하면 적용됩니다.",
        )

    def _on_files_dropped(self, paths: list[str]):
        if not self.config:
            QMessageBox.warning(self, "설정 필요", ".env 파일에 API 키를 먼저 입력해주세요.")
            return

        if self._thread and self._thread.isRunning():
            QMessageBox.information(self, "처리 중", "현재 처리가 완료된 후 추가해주세요.")
            return

        new_paths = [p for p in paths if p not in self._item_rows]
        for path in new_paths:
            row = ItemRow(path)
            self._item_rows[path] = row
            self.list_layout.insertWidget(self.list_layout.count() - 1, row)

        self._start_processing(new_paths)

    def _start_processing(self, paths: list[str]):
        worker = Worker(paths, self.config)
        worker.status_changed.connect(self._on_status_changed)
        worker.finished.connect(self._on_finished)
        worker.error.connect(self._on_error)

        self._thread = WorkerThread(worker)
        self._thread.start()

    def _on_status_changed(self, path: str, status_key: str, message: str):
        if path in self._item_rows:
            self._item_rows[path].update_status(status_key, message)

    def _on_finished(self, path: str, url: str):
        if path in self._item_rows:
            self._item_rows[path].set_done(url)

    def _on_error(self, path: str, message: str):
        if path in self._item_rows:
            self._item_rows[path].set_error(message)

    def _clear_list(self):
        if self._thread and self._thread.isRunning():
            QMessageBox.information(self, "처리 중", "처리가 완료된 후 초기화해주세요.")
            return
        for row in self._item_rows.values():
            row.deleteLater()
        self._item_rows.clear()
