from __future__ import annotations

import sys

from .ai import AIEnhancer, OpenAICompatibleClient
from .config import load_config


def format_startup_error(exc: Exception) -> str:
    text = str(exc)
    if isinstance(exc, ModuleNotFoundError) and "PySide6" in text:
        return "桌面 UI 依赖 PySide6 未安装。请运行：python -m pip install -e .[ui]"
    if isinstance(exc, ModuleNotFoundError) and "PIL" in text:
        return "桌面 UI 依赖 Pillow 未安装。请运行：python -m pip install -e .[ui]"
    return f"应用启动失败：{exc}"


def build_pipeline():
    from .capture import ScreenCapture
    from .ocr import PaddleOcrEngine
    from .pipeline import TranslationPipeline
    from .translate import BasicTranslator

    config = load_config()
    enhancer = AIEnhancer(OpenAICompatibleClient(config)) if config.ai_ready else None
    pipeline = TranslationPipeline(
        ocr_engine=PaddleOcrEngine(),
        translator=BasicTranslator(config.target_language),
        ai_enhancer=enhancer,
    )
    return pipeline, ScreenCapture(), config.global_hotkey


def main() -> int:
    try:
        from .ui import run_desktop_app

        pipeline, capture, hotkey = build_pipeline()

        def on_select(region):
            image = capture.grab(region)
            return pipeline.run(image)

        return run_desktop_app(on_select, hotkey)
    except ModuleNotFoundError as exc:
        print(format_startup_error(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
