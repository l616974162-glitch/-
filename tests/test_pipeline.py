from PIL import Image

from screen_translator.ocr import StubOcrEngine
from screen_translator.pipeline import TranslationPipeline
from screen_translator.translate import BasicTranslator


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

