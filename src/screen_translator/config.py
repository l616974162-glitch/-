from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _load_dotenv() -> None:
    try:
        from dotenv import load_dotenv
    except ImportError:
        return
    load_dotenv()


def _as_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class AppConfig:
    ai_base_url: str
    ai_api_key: str
    ai_model: str
    target_language: str
    enable_ai_enhance: bool
    global_hotkey: str

    @property
    def ai_ready(self) -> bool:
        return self.enable_ai_enhance and bool(self.ai_api_key.strip())


def load_config(env_file: str | Path | None = None) -> AppConfig:
    if env_file:
        try:
            from dotenv import load_dotenv
        except ImportError:
            pass
        else:
            load_dotenv(env_file)
    else:
        _load_dotenv()

    return AppConfig(
        ai_base_url=os.getenv("AI_BASE_URL", "https://api.openai.com/v1").rstrip("/"),
        ai_api_key=os.getenv("AI_API_KEY", ""),
        ai_model=os.getenv("AI_MODEL", "gpt-4o-mini"),
        target_language=os.getenv("TARGET_LANGUAGE", "zh-CN"),
        enable_ai_enhance=_as_bool(os.getenv("ENABLE_AI_ENHANCE"), False),
        global_hotkey=os.getenv("GLOBAL_HOTKEY", "<ctrl>+<shift>+t"),
    )

