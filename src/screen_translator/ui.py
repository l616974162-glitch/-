from __future__ import annotations

import html
from collections.abc import Callable

from .capture import CaptureRegion
from .hotkeys import GlobalHotkey
from .models import ScreenTranslation


def run_desktop_app(on_select: Callable[[CaptureRegion], ScreenTranslation], hotkey: str) -> int:
    from PySide6.QtCore import QPoint, QRect, Qt, QThread, Signal
    from PySide6.QtGui import QAction, QColor, QPainter, QPen
    from PySide6.QtWidgets import (
        QApplication,
        QLabel,
        QMainWindow,
        QMenu,
        QMessageBox,
        QPushButton,
        QSystemTrayIcon,
        QTextBrowser,
        QVBoxLayout,
        QWidget,
    )

    class Worker(QThread):
        done = Signal(object)
        failed = Signal(str)

        def __init__(self, region: CaptureRegion):
            super().__init__()
            self.region = region

        def run(self) -> None:
            try:
                self.done.emit(on_select(self.region))
            except Exception as exc:
                self.failed.emit(str(exc))

    class SelectionOverlay(QWidget):
        selected = Signal(object)

        def __init__(self):
            super().__init__()
            self.start = QPoint()
            self.end = QPoint()
            self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
            self.setAttribute(Qt.WA_TranslucentBackground)
            self.setCursor(Qt.CrossCursor)
            geometry = QApplication.primaryScreen().virtualGeometry()
            self.setGeometry(geometry)

        def mousePressEvent(self, event):
            self.start = event.globalPosition().toPoint()
            self.end = self.start
            self.update()

        def mouseMoveEvent(self, event):
            self.end = event.globalPosition().toPoint()
            self.update()

        def mouseReleaseEvent(self, event):
            self.end = event.globalPosition().toPoint()
            self.hide()
            region = CaptureRegion(self.start.x(), self.start.y(), self.end.x(), self.end.y()).normalized()
            self.selected.emit(region)

        def paintEvent(self, event):
            painter = QPainter(self)
            painter.fillRect(self.rect(), QColor(0, 0, 0, 80))
            if self.start and self.end:
                rect = QRect(self.mapFromGlobal(self.start), self.mapFromGlobal(self.end)).normalized()
                painter.setPen(QPen(QColor("#37c6ff"), 2))
                painter.fillRect(rect, QColor(55, 198, 255, 45))
                painter.drawRect(rect)

    class ResultBubble(QWidget):
        def __init__(self):
            super().__init__()
            self.setWindowFlags(Qt.Tool | Qt.WindowStaysOnTopHint)
            self.setWindowTitle("屏幕翻译结果")
            self.resize(460, 420)
            self.text = QTextBrowser()
            layout = QVBoxLayout(self)
            layout.addWidget(self.text)

        def show_result(self, result: ScreenTranslation):
            self.text.setHtml(render_result(result))
            self.show()
            self.raise_()
            self.activateWindow()

    class MainWindow(QMainWindow):
        request_selection = Signal()

        def __init__(self):
            super().__init__()
            self.setWindowTitle("屏幕级 AI 翻译")
            self.resize(420, 220)
            self.overlay = SelectionOverlay()
            self.bubble = ResultBubble()
            self.worker = None
            self.hotkey = None

            title = QLabel("屏幕级 AI 翻译工具")
            title.setStyleSheet("font-size: 20px; font-weight: 700;")
            hint = QLabel(f"快捷键：{hotkey}\n点击按钮后拖拽框选屏幕文字。")
            button = QPushButton("开始框选")
            button.clicked.connect(self.start_selection)

            container = QWidget()
            layout = QVBoxLayout(container)
            layout.addWidget(title)
            layout.addWidget(hint)
            layout.addWidget(button)
            self.setCentralWidget(container)

            self.overlay.selected.connect(self.process_region)
            self.request_selection.connect(self.start_selection)
            self._setup_tray()
            self._setup_hotkey()

        def _setup_tray(self):
            self.tray = QSystemTrayIcon(self)
            self.tray.setToolTip("屏幕级 AI 翻译")
            menu = QMenu()
            start_action = QAction("开始框选", self)
            start_action.triggered.connect(self.start_selection)
            quit_action = QAction("退出", self)
            quit_action.triggered.connect(QApplication.instance().quit)
            menu.addAction(start_action)
            menu.addAction(quit_action)
            self.tray.setContextMenu(menu)
            self.tray.show()

        def start_selection(self):
            self.overlay.showFullScreen()
            self.overlay.raise_()
            self.overlay.activateWindow()

        def _setup_hotkey(self):
            try:
                self.hotkey = GlobalHotkey(hotkey, self.request_selection.emit)
                self.hotkey.start()
            except Exception as exc:
                QMessageBox.warning(self, "快捷键不可用", f"全局快捷键启动失败：{exc}\n仍可点击主窗口按钮使用。")

        def closeEvent(self, event):
            if self.hotkey:
                self.hotkey.stop()
            super().closeEvent(event)

        def process_region(self, region: CaptureRegion):
            if not region.is_valid:
                QMessageBox.information(self, "提示", "框选区域太小，请重新选择。")
                return
            self.bubble.text.setHtml("<p>正在识别和翻译...</p>")
            self.bubble.show()
            self.worker = Worker(region)
            self.worker.done.connect(self.bubble.show_result)
            self.worker.failed.connect(lambda message: QMessageBox.warning(self, "处理失败", message))
            self.worker.start()

    def render_result(result: ScreenTranslation) -> str:
        card = result.context
        replies = "".join(f"<li>{html.escape(item)}</li>" for item in card.reply_suggestions)
        note = f"<p><b>提示：</b>{html.escape(result.translation.note)}</p>" if result.translation.note else ""
        return f"""
        <h2>译文</h2>
        <p>{html.escape(result.translation.translated_text).replace(chr(10), '<br>')}</p>
        {note}
        <h3>情境卡片</h3>
        <p><b>类型：</b>{html.escape(card.content_type)}</p>
        <p><b>要点：</b>{html.escape(card.summary)}</p>
        <p><b>建议：</b>{html.escape(card.action_advice).replace(chr(10), '<br>')}</p>
        <p><b>语气：</b>{html.escape(card.tone)}</p>
        <p><b>错误解释：</b>{html.escape(card.error_explanation)}</p>
        <ul>{replies}</ul>
        <h3>OCR 原文</h3>
        <p>{html.escape(result.ocr.text).replace(chr(10), '<br>')}</p>
        <p><b>置信度：</b>{result.ocr.confidence:.2f} / <b>AI增强：</b>{"已启用" if result.ai_enabled else "未启用"}</p>
        """

    app = QApplication.instance() or QApplication([])
    window = MainWindow()
    app.aboutToQuit.connect(lambda: window.hotkey.stop() if window.hotkey else None)
    window.show()
    return app.exec()
