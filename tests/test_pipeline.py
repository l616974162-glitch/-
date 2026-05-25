import sys

import numpy as np
from PIL import Image

from screen_translator.models import OcrResult
from screen_translator.ocr import PaddleOcrEngine, StubOcrEngine
from screen_translator.pipeline import TranslationPipeline
from screen_translator.translate import BasicTranslator


class MissingOcrEngine:
    def recognize(self, image):
        return OcrResult(
            text="",
            confidence=0.0,
            error_message="PaddleOCR 未安装。请运行 python -m pip install -e .[ocr]",
        )


def test_pipeline_without_ai_uses_fallback_context():
    pipeline = TranslationPipeline(
        ocr_engine=StubOcrEngine("Error: permission denied"),
        translator=BasicTranslator(),
        ai_enhancer=None,
    )

    result = pipeline.run(Image.new("RGB", (10, 10), "white"))

    assert result.ocr.has_text
    assert result.context.content_type == "error"
    assert result.ai_enabled is False


def test_paddle_ocr_engine_reports_missing_dependency(monkeypatch):
    monkeypatch.setitem(sys.modules, "paddleocr", None)

    result = PaddleOcrEngine().recognize(Image.new("RGB", (10, 10), "white"))

    assert result.error_message
    assert "PaddleOCR" in result.error_message
    assert ".[ocr]" in result.error_message


def test_paddle_ocr_engine_converts_pillow_image_for_engine():
    class CapturingEngine:
        def ocr(self, image, cls):
            assert isinstance(image, np.ndarray)
            assert cls is True
            return []

    engine = PaddleOcrEngine()
    engine._engine = CapturingEngine()

    result = engine.recognize(Image.new("RGB", (10, 10), "white"))

    assert result.text == ""


def test_pipeline_reports_missing_ocr_without_crashing():
    pipeline = TranslationPipeline(
        ocr_engine=MissingOcrEngine(),
        translator=BasicTranslator(),
        ai_enhancer=None,
    )

    result = pipeline.run(Image.new("RGB", (10, 10), "white"))

    assert result.ocr.error_message
    assert "PaddleOCR" in result.context.action_advice
    assert result.ai_enabled is False

