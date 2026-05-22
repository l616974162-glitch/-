from __future__ import annotations

import sys

from .ai import AIEnhancer, OpenAICompatibleClient
from .capture import ScreenCapture
from .config import load_config
from .ocr import PaddleOcrEngine
from .pipeline import TranslationPipeline
from .translate import BasicTranslator
from .ui import run_desktop_app


def build_pipeline() -> tuple[TranslationPipeline, ScreenCapture, str]:
    config = load_config()
    enhancer = AIEnhancer(OpenAICompatibleClient(config)) if config.ai_ready else None
    pipeline = TranslationPipeline(
        ocr_engine=PaddleOcrEngine(),
        translator=BasicTranslator(config.target_language),
        ai_enhancer=enhancer,
    )
    return pipeline, ScreenCapture(), config.global_hotkey


def main() -> int:
    pipeline, capture, hotkey = build_pipeline()

    def on_select(region):
        image = capture.grab(region)
        return pipeline.run(image)

    return run_desktop_app(on_select, hotkey)


if __name__ == "__main__":
    raise SystemExit(main())
