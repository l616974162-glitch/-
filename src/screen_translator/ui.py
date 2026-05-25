from __future__ import annotations

import html
from collections.abc import Callable

from .capture import CaptureRegion
from .hotkeys import GlobalHotkey
from .models import ScreenTranslation


APP_STYLESHEET = """
QWidget {
    color: #29241f;
    font-family: "Microsoft YaHei UI", "Segoe UI", sans-serif;
}
QFrame#paper {
    background-color: #faf5ea;
    border: 1px solid rgba(91, 70, 45, 34);
    border-radius: 24px;
}
QFrame#titleBar {
    background: transparent;
    border: none;
    border-bottom: 1px solid rgba(90, 68, 43, 20);
}
QLabel#brand {
    color: #fff8eb;
    background-color: #955a38;
    border-radius: 7px;
    font-family: Georgia;
    font-size: 14px;
    font-style: italic;
    font-weight: 600;
}
QLabel#identity {
    color: #77695a;
    font-size: 11px;
    font-weight: 600;
}
QPushButton#windowButton {
    color: #8c7c6a;
    background: transparent;
    border: none;
    border-radius: 8px;
    font-size: 17px;
}
QPushButton#windowButton:hover {
    background-color: rgba(104, 82, 57, 18);
}
QPushButton#closeButton {
    color: #8c7c6a;
    background: transparent;
    border: none;
    border-radius: 8px;
    font-size: 17px;
}
QPushButton#closeButton:hover {
    color: #fff8eb;
    background-color: #955a38;
}
QLabel#eyebrow {
    color: #955a38;
    font-size: 10px;
    font-weight: 700;
}
QLabel#headline {
    color: #29241f;
    font-family: "STSong", "SimSun", serif;
    font-size: 29px;
    font-weight: 600;
}
QLabel#description {
    color: #77695a;
    font-size: 13px;
}
QFrame#shortcutCard {
    background-color: rgba(238, 224, 207, 138);
    border: 1px solid rgba(132, 99, 61, 34);
    border-radius: 14px;
}
QLabel#subtle {
    color: #77695a;
    font-size: 12px;
}
QLabel#key {
    color: #544537;
    background-color: #fffbf3;
    border-radius: 8px;
    padding: 7px 8px;
    font-family: "Segoe UI", sans-serif;
    font-size: 11px;
    font-weight: 600;
}
QLabel#plus {
    color: #a38d72;
}
QPushButton#ghostButton {
    color: #955a38;
    background-color: rgba(255, 251, 243, 166);
    border: 1px solid rgba(132, 99, 61, 46);
    border-radius: 9px;
    padding: 7px 10px;
    font-size: 11px;
    font-weight: 600;
}
QPushButton#ghostButton:hover {
    background-color: #fffbf3;
}
QPushButton#primaryButton {
    color: #fff9ee;
    background-color: #955a38;
    border: none;
    border-radius: 14px;
    padding: 15px 20px;
    text-align: left;
    font-size: 14px;
    font-weight: 600;
}
QPushButton#primaryButton:hover {
    background-color: #7e482d;
}
QPushButton#noticeButton {
    color: #fff9ee;
    background-color: #955a38;
    border: none;
    border-radius: 11px;
    padding: 10px 26px;
    font-size: 13px;
    font-weight: 600;
}
QPushButton#noticeButton:hover {
    background-color: #7e482d;
}
QLabel#statusTitle {
    color: #534538;
    font-size: 12px;
    font-weight: 600;
}
QLabel#statusValue {
    color: #72826d;
    font-size: 11px;
}
QFrame#staticToggle {
    background-color: #955a38;
    border-radius: 14px;
}
QLabel#toggleThumb {
    background-color: #fffaf1;
    border-radius: 11px;
}
QLabel#tip {
    color: #514335;
    background-color: #fffbf3;
    border: 1px solid rgba(91, 70, 45, 33);
    border-radius: 13px;
    padding: 13px 20px;
    font-size: 13px;
    font-weight: 600;
}
QLabel#measure {
    color: #fff4e3;
    background-color: #955a38;
    border-radius: 8px;
    padding: 7px 10px;
    font-size: 11px;
}
"""


RESULT_DOCUMENT_STYLESHEET = """
body {
    color: #29241f;
    background-color: #faf5ea;
    font-family: "Microsoft YaHei UI", "Segoe UI", sans-serif;
    margin: 6px 8px;
}
.status {
    color: #72826d;
    background-color: #edf0e9;
    padding: 7px 12px;
    font-size: 11px;
    font-weight: 600;
}
.label {
    color: #955a38;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 3px;
    margin-top: 22px;
}
.translation {
    color: #29241f;
    font-family: "STSong", "SimSun", serif;
    font-size: 27px;
    line-height: 1.55;
    margin: 10px 0 20px;
}
.advice {
    color: #5c4a39;
    background-color: #eee0cf;
    border-left: 3px solid #cf9d5f;
    padding: 13px 16px;
    margin-bottom: 18px;
    line-height: 1.65;
}
.detail-button {
    color: #955a38;
    border-top: 1px solid #e3d8c8;
    border-bottom: 1px dashed #e3d8c8;
    font-weight: 600;
    padding: 13px 2px;
    margin: 4px 0 13px;
}
.details {
    color: #5c4a39;
    background-color: #f2e9dc;
    padding: 11px 14px;
    font-size: 12px;
    line-height: 1.6;
}
.details b {
    color: #493c30;
}
.meta {
    color: #95836e;
    font-size: 11px;
}
"""


NOTICE_DOCUMENT_STYLESHEET = """
body {
    color: #29241f;
    background-color: #faf5ea;
    font-family: "Microsoft YaHei UI", "Segoe UI", sans-serif;
    margin: 0;
}
.notice-label {
    color: #955a38;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 2px;
}
.notice-title {
    color: #29241f;
    font-family: "STSong", "SimSun", serif;
    font-size: 22px;
    font-weight: 600;
    margin: 9px 0 7px;
}
.notice-message {
    color: #77695a;
    font-size: 13px;
    line-height: 1.7;
    margin: 0;
}
"""


def render_result(result: ScreenTranslation) -> str:
    card = result.context
    status = "AI 增强已启用" if result.ai_enabled else "基础翻译"
    advice = card.action_advice or result.translation.note or "暂无额外建议。"
    summary = card.summary or "暂无情境摘要"
    tone = card.tone or "未识别"
    explanation = card.error_explanation or "无"
    replies = "".join(f"<li>{html.escape(item)}</li>" for item in card.reply_suggestions)
    reply_section = f"<p><b>建议回复</b></p><ul>{replies}</ul>" if replies else ""
    return f"""
    <div class="status">●　{status}</div>
    <div class="label">译文</div>
    <p class="translation">{html.escape(result.translation.translated_text).replace(chr(10), '<br>')}</p>
    <div class="advice"><b>建议</b><br>{html.escape(advice).replace(chr(10), '<br>')}</div>
    <div class="detail-button">展开详情　　　　　　　　　　　　　　　　　⌄</div>
    <div class="details">
      <p><b>情境类型</b>　{html.escape(card.content_type)}　　<b>语气</b>　{html.escape(tone)}</p>
      <p><b>要点</b>　{html.escape(summary)}</p>
      <p><b>错误解释</b>　{html.escape(explanation)}</p>
      {reply_section}
      <p><b>OCR 原文</b><br>{html.escape(result.ocr.text).replace(chr(10), '<br>')}</p>
      <p class="meta">置信度 {result.ocr.confidence:.2f}</p>
    </div>
    """


def render_notice(title: str, message: str) -> str:
    return f"""
    <div class="notice-label">SELECTION NOTICE</div>
    <p class="notice-title">{html.escape(title)}</p>
    <p class="notice-message">{html.escape(message)}</p>
    """


def run_desktop_app(on_select: Callable[[CaptureRegion], ScreenTranslation], hotkey: str) -> int:
    from PySide6.QtCore import QPoint, QRect, Qt, QThread, Signal
    from PySide6.QtGui import QAction, QColor, QPainter, QPen
    from PySide6.QtWidgets import (
        QApplication,
        QDialog,
        QFrame,
        QGraphicsDropShadowEffect,
        QHBoxLayout,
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

    def paper_shadow(widget: QWidget) -> None:
        shadow = QGraphicsDropShadowEffect(widget)
        shadow.setBlurRadius(44)
        shadow.setColor(QColor(65, 47, 28, 50))
        shadow.setOffset(0, 14)
        widget.setGraphicsEffect(shadow)

    def brand_label() -> QLabel:
        brand = QLabel("A")
        brand.setObjectName("brand")
        brand.setFixedSize(22, 22)
        brand.setAlignment(Qt.AlignCenter)
        return brand

    class WindowTitleBar(QFrame):
        def __init__(self, window: QWidget, identity: str, show_minimize: bool = True):
            super().__init__()
            self._window = window
            self._drag_offset = None
            self.setObjectName("titleBar")
            self.setFixedHeight(50)
            layout = QHBoxLayout(self)
            layout.setContentsMargins(20, 0, 18, 0)
            layout.setSpacing(9)
            layout.addWidget(brand_label())
            title = QLabel(identity)
            title.setObjectName("identity")
            layout.addWidget(title)
            layout.addStretch()
            if show_minimize:
                minimize = QPushButton("−")
                minimize.setObjectName("windowButton")
                minimize.setFixedSize(29, 27)
                minimize.clicked.connect(window.showMinimized)
                layout.addWidget(minimize)
            close = QPushButton("×")
            close.setObjectName("closeButton")
            close.setFixedSize(29, 27)
            close.clicked.connect(window.close)
            layout.addWidget(close)

        def mousePressEvent(self, event):
            if event.button() == Qt.LeftButton:
                self._drag_offset = event.globalPosition().toPoint() - self._window.frameGeometry().topLeft()
                event.accept()

        def mouseMoveEvent(self, event):
            if self._drag_offset is not None and event.buttons() & Qt.LeftButton:
                self._window.move(event.globalPosition().toPoint() - self._drag_offset)
                event.accept()

        def mouseReleaseEvent(self, event):
            self._drag_offset = None
            event.accept()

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
            self.dragging = False
            self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
            self.setAttribute(Qt.WA_TranslucentBackground)
            self.setCursor(Qt.CrossCursor)
            self.setStyleSheet(APP_STYLESHEET)
            geometry = QApplication.primaryScreen().virtualGeometry()
            self.setGeometry(geometry)
            self.tip = QLabel("拖拽选择文字区域    │    Esc  取消", self)
            self.tip.setObjectName("tip")
            self.tip.adjustSize()
            self.measure = QLabel("", self)
            self.measure.setObjectName("measure")
            self.measure.hide()

        def showEvent(self, event):
            self.tip.adjustSize()
            self.tip.move((self.width() - self.tip.width()) // 2, 28)
            self.measure.hide()
            self.dragging = False
            super().showEvent(event)

        def mousePressEvent(self, event):
            self.start = event.globalPosition().toPoint()
            self.end = self.start
            self.dragging = True
            self.update()

        def mouseMoveEvent(self, event):
            if not self.dragging:
                return
            self.end = event.globalPosition().toPoint()
            rect = QRect(self.mapFromGlobal(self.start), self.mapFromGlobal(self.end)).normalized()
            self.measure.setText(f"{rect.width()} x {rect.height()}")
            self.measure.adjustSize()
            self.measure.move(min(rect.right() - self.measure.width(), self.width() - self.measure.width() - 16), min(rect.bottom() + 9, self.height() - self.measure.height() - 16))
            self.measure.show()
            self.update()

        def mouseReleaseEvent(self, event):
            self.end = event.globalPosition().toPoint()
            self.dragging = False
            self.hide()
            region = CaptureRegion(self.start.x(), self.start.y(), self.end.x(), self.end.y()).normalized()
            self.selected.emit(region)

        def paintEvent(self, event):
            painter = QPainter(self)
            painter.fillRect(self.rect(), QColor(51, 44, 36, 125))
            if self.dragging:
                rect = QRect(self.mapFromGlobal(self.start), self.mapFromGlobal(self.end)).normalized()
                painter.setPen(QPen(QColor("#955a38"), 2))
                painter.fillRect(rect, QColor(255, 251, 243, 42))
                painter.drawRect(rect)

    class ResultBubble(QWidget):
        def __init__(self):
            super().__init__()
            self.setWindowFlags(Qt.FramelessWindowHint | Qt.Tool | Qt.WindowStaysOnTopHint)
            self.setAttribute(Qt.WA_TranslucentBackground)
            self.setWindowTitle("屏幕翻译结果")
            self.resize(560, 650)
            self.setStyleSheet(APP_STYLESHEET)

            outer = QVBoxLayout(self)
            outer.setContentsMargins(12, 12, 12, 12)
            paper = QFrame()
            paper.setObjectName("paper")
            paper_shadow(paper)
            paper_layout = QVBoxLayout(paper)
            paper_layout.setContentsMargins(0, 0, 0, 0)
            paper_layout.setSpacing(0)
            paper_layout.addWidget(WindowTitleBar(self, "TRANSLATION NOTE"))
            self.text = QTextBrowser()
            self.text.setFrameShape(QFrame.NoFrame)
            self.text.setStyleSheet("QTextBrowser { background: transparent; border: none; padding: 20px 22px 22px; }")
            self.text.document().setDefaultStyleSheet(RESULT_DOCUMENT_STYLESHEET)
            paper_layout.addWidget(self.text)
            outer.addWidget(paper)

        def show_result(self, result: ScreenTranslation):
            self.text.setHtml(render_result(result))
            self.show()
            self.raise_()
            self.activateWindow()

    class PaperNoticeDialog(QDialog):
        def __init__(self, parent: QWidget, title: str, message: str):
            super().__init__(parent)
            self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
            self.setAttribute(Qt.WA_TranslucentBackground)
            self.setModal(True)
            self.setFixedSize(410, 262)
            self.setStyleSheet(APP_STYLESHEET)

            outer = QVBoxLayout(self)
            outer.setContentsMargins(12, 12, 12, 12)
            paper = QFrame()
            paper.setObjectName("paper")
            paper_shadow(paper)
            paper_layout = QVBoxLayout(paper)
            paper_layout.setContentsMargins(0, 0, 0, 0)
            paper_layout.setSpacing(0)
            paper_layout.addWidget(WindowTitleBar(self, "SCREEN TRANSLATOR", show_minimize=False))

            content = QWidget()
            content_layout = QVBoxLayout(content)
            content_layout.setContentsMargins(29, 22, 29, 22)
            content_layout.setSpacing(0)
            text = QTextBrowser()
            text.setFrameShape(QFrame.NoFrame)
            text.setFixedHeight(104)
            text.setStyleSheet("QTextBrowser { background: transparent; border: none; }")
            text.document().setDefaultStyleSheet(NOTICE_DOCUMENT_STYLESHEET)
            text.setHtml(render_notice(title, message))
            content_layout.addWidget(text)
            content_layout.addStretch()
            actions = QHBoxLayout()
            actions.addStretch()
            confirm = QPushButton("知道了")
            confirm.setObjectName("noticeButton")
            confirm.clicked.connect(self.accept)
            actions.addWidget(confirm)
            content_layout.addLayout(actions)
            paper_layout.addWidget(content)
            outer.addWidget(paper)

    class MainWindow(QMainWindow):
        request_selection = Signal()

        def __init__(self):
            super().__init__()
            self.setWindowFlags(Qt.FramelessWindowHint | Qt.Window)
            self.setAttribute(Qt.WA_TranslucentBackground)
            self.setWindowTitle("屏幕级 AI 翻译")
            self.resize(452, 484)
            self.setStyleSheet(APP_STYLESHEET)
            self.overlay = SelectionOverlay()
            self.bubble = ResultBubble()
            self.worker = None
            self.hotkey = None

            central = QWidget()
            outer = QVBoxLayout(central)
            outer.setContentsMargins(12, 12, 12, 12)
            paper = QFrame()
            paper.setObjectName("paper")
            paper_shadow(paper)
            paper_layout = QVBoxLayout(paper)
            paper_layout.setContentsMargins(0, 0, 0, 0)
            paper_layout.setSpacing(0)
            paper_layout.addWidget(WindowTitleBar(self, "SCREEN TRANSLATOR"))

            panel = QWidget()
            content = QVBoxLayout(panel)
            content.setContentsMargins(38, 29, 38, 30)
            content.setSpacing(0)
            eyebrow = QLabel("—   INSTANT READING")
            eyebrow.setObjectName("eyebrow")
            content.addWidget(eyebrow)
            content.addSpacing(15)
            title = QLabel("屏幕级 AI 翻译")
            title.setObjectName("headline")
            content.addWidget(title)
            content.addSpacing(9)
            hint = QLabel("框选屏幕上的文字，立即获得译文与语境建议。")
            hint.setObjectName("description")
            hint.setWordWrap(True)
            content.addWidget(hint)
            content.addSpacing(23)

            shortcut_card = QFrame()
            shortcut_card.setObjectName("shortcutCard")
            shortcut_layout = QHBoxLayout(shortcut_card)
            shortcut_layout.setContentsMargins(15, 11, 11, 11)
            shortcut_layout.setSpacing(6)
            shortcut = QLabel("快捷键")
            shortcut.setObjectName("subtle")
            shortcut_layout.addWidget(shortcut)
            shortcut_layout.addStretch()
            tokens = hotkey.replace("<", "").replace(">", "").split("+")
            for index, token in enumerate(tokens):
                if index:
                    plus = QLabel("+")
                    plus.setObjectName("plus")
                    shortcut_layout.addWidget(plus)
                key = QLabel(token.strip().title())
                key.setObjectName("key")
                shortcut_layout.addWidget(key)
            customize = QPushButton("自定义")
            customize.setObjectName("ghostButton")
            customize.setToolTip("功能将在后续版本提供")
            shortcut_layout.addSpacing(3)
            shortcut_layout.addWidget(customize)
            content.addWidget(shortcut_card)
            content.addSpacing(19)

            button = QPushButton("开始框选                                             →")
            button.setObjectName("primaryButton")
            button.setFixedHeight(56)
            button.clicked.connect(self.start_selection)
            content.addWidget(button)
            content.addSpacing(20)

            status_row = QHBoxLayout()
            status_copy = QVBoxLayout()
            status_copy.setSpacing(3)
            status_title = QLabel("AI 增强")
            status_title.setObjectName("statusTitle")
            status_copy.addWidget(status_title)
            status_value = QLabel("已开启 · 提供语境建议")
            status_value.setObjectName("statusValue")
            status_copy.addWidget(status_value)
            status_row.addLayout(status_copy)
            status_row.addStretch()
            toggle = QFrame()
            toggle.setObjectName("staticToggle")
            toggle.setToolTip("功能将在后续版本提供")
            toggle.setFixedSize(50, 29)
            toggle_thumb = QLabel(toggle)
            toggle_thumb.setObjectName("toggleThumb")
            toggle_thumb.setGeometry(25, 3, 23, 23)
            status_row.addWidget(toggle)
            content.addLayout(status_row)
            paper_layout.addWidget(panel)
            outer.addWidget(paper)
            self.setCentralWidget(central)

            self.overlay.selected.connect(self.process_region)
            self.request_selection.connect(self.start_selection)
            self._setup_tray()
            self._setup_hotkey()

        def _setup_tray(self):
            self.tray = QSystemTrayIcon(self)
            self.tray.setToolTip("屏幕级 AI 翻译")
            menu = QMenu()
            menu.setStyleSheet(
                "QMenu { background: #fffbf3; color: #544537; border: 1px solid #e0d2c0; padding: 7px; }"
                "QMenu::item { padding: 9px 24px; border-radius: 7px; }"
                "QMenu::item:selected { background: #eee0cf; color: #955a38; }"
            )
            start_action = QAction("开始框选", self)
            start_action.triggered.connect(self.start_selection)
            quit_action = QAction("退出", self)
            quit_action.triggered.connect(QApplication.instance().quit)
            menu.addAction(start_action)
            menu.addSeparator()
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
                PaperNoticeDialog(self, "未识别到有效区域", "框选区域太小，请重新选择。").exec()
                return
            self.bubble.text.setHtml('<p class="translation">正在识别和翻译...</p>')
            self.bubble.show()
            self.worker = Worker(region)
            self.worker.done.connect(self.bubble.show_result)
            self.worker.failed.connect(lambda message: QMessageBox.warning(self, "处理失败", message))
            self.worker.start()

    app = QApplication.instance() or QApplication([])
    window = MainWindow()
    app.aboutToQuit.connect(lambda: window.hotkey.stop() if window.hotkey else None)
    window.show()
    return app.exec()
