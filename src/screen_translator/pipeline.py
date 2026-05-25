from __future__ import annotations

from dataclasses import dataclass

from PIL import Image

from .ai import AIEnhancer, fallback_context
from .models import ContextCard, ScreenTranslation, TranslationResult
from .ocr import PaddleOcrEngine
from .translate import BasicTranslator


@dataclass
class TranslationPipeline:
    ocr_engine: PaddleOcrEngine
    translator: BasicTranslator
    ai_enhancer: AIEnhancer | None = None

    def run(self, image: Image.Image) -> ScreenTranslation:
        ocr = self.ocr_engine.recognize(image)
        translation = self.translator.translate(ocr.text)

        if ocr.error_message:
            translation = TranslationResult(
                source_text=ocr.text,
                translated_text="",
                provider="ocr-unavailable",
                note=ocr.error_message,
            )
            context = ContextCard(
                summary="OCR 依赖不可用，尚未识别屏幕文字。",
                action_advice=f"{ocr.error_message}\n也可以运行 python -m screen_translator doctor 查看环境状态。",
            )
            return ScreenTranslation(ocr, translation, context, ai_enabled=False)

        if not ocr.has_text:
            return ScreenTranslation(ocr, translation, fallback_context(""), ai_enabled=False)

        if self.ai_enhancer:
            try:
                enhanced_translation, context = self.ai_enhancer.enhance(ocr.text, translation)
                return ScreenTranslation(ocr, enhanced_translation, context, ai_enabled=True)
            except Exception as exc:
                context = fallback_context(ocr.text)
                context = type(context)(
                    content_type=context.content_type,
                    summary=context.summary,
                    action_advice=f"{context.action_advice}\nAI 增强失败：{exc}",
                    tone=context.tone,
                    error_explanation=context.error_explanation,
                    reply_suggestions=context.reply_suggestions,
                )
                return ScreenTranslation(ocr, translation, context, ai_enabled=False)

        return ScreenTranslation(ocr, translation, fallback_context(ocr.text), ai_enabled=False)

