from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal


ContentType = Literal["error", "dialog", "article", "chat", "email", "ui", "unknown"]


@dataclass(frozen=True)
class OcrResult:
    text: str
    confidence: float = 0.0

    @property
    def has_text(self) -> bool:
        return bool(self.text.strip())


@dataclass(frozen=True)
class TranslationResult:
    source_text: str
    translated_text: str
    provider: str
    note: str = ""


@dataclass(frozen=True)
class ContextCard:
    content_type: ContentType = "unknown"
    summary: str = ""
    action_advice: str = ""
    tone: str = ""
    error_explanation: str = ""
    reply_suggestions: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class ScreenTranslation:
    ocr: OcrResult
    translation: TranslationResult
    context: ContextCard
    ai_enabled: bool

