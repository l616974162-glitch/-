from __future__ import annotations

from pathlib import Path
from typing import Any

from PIL import Image

from .models import OcrResult


class PaddleOcrEngine:
    def __init__(self) -> None:
        self._engine: Any | None = None

    def recognize(self, image: Image.Image | str | Path) -> OcrResult:
        try:
            engine = self._get_engine()
        except RuntimeError as exc:
            return OcrResult("", 0.0, str(exc))
        if isinstance(image, Image.Image):
            import numpy as np

            image = np.array(image)
        result = engine.ocr(image, cls=True)
        lines: list[str] = []
        scores: list[float] = []

        for page in result or []:
            for item in page or []:
                if len(item) < 2:
                    continue
                text_score = item[1]
                if not isinstance(text_score, (list, tuple)) or len(text_score) < 2:
                    continue
                text = str(text_score[0]).strip()
                if text:
                    lines.append(text)
                    try:
                        scores.append(float(text_score[1]))
                    except (TypeError, ValueError):
                        pass

        confidence = sum(scores) / len(scores) if scores else 0.0
        return OcrResult("\n".join(lines), confidence)

    def _get_engine(self) -> Any:
        if self._engine is None:
            try:
                from paddleocr import PaddleOCR
            except ImportError as exc:
                raise RuntimeError("PaddleOCR 未安装。请运行 python -m pip install -e .[ocr]") from exc
            self._engine = PaddleOCR(use_angle_cls=True, lang="ch", show_log=False)
        return self._engine


class StubOcrEngine:
    def __init__(self, text: str):
        self.text = text

    def recognize(self, image: object) -> OcrResult:
        return OcrResult(self.text, 1.0 if self.text else 0.0)

