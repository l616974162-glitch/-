from __future__ import annotations

import importlib
import os
import platform
import sys
from collections.abc import Mapping
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

from dotenv import dotenv_values


class CheckStatus(str, Enum):
    OK = "OK"
    MISSING = "MISSING"
    WARN = "WARN"
    SKIP = "SKIP"


@dataclass(frozen=True)
class DiagnosticCheck:
    name: str
    status: CheckStatus
    message: str
    fix: str = ""


def check_python_version() -> DiagnosticCheck:
    version = sys.version_info
    if version >= (3, 10):
        return DiagnosticCheck("Python", CheckStatus.OK, f"Python {version.major}.{version.minor} 可用")
    return DiagnosticCheck(
        "Python",
        CheckStatus.MISSING,
        "需要 Python 3.10 或更高版本",
        "安装 Python 3.10+ 后重新创建虚拟环境",
    )


def check_windows() -> DiagnosticCheck:
    system = platform.system()
    if system == "Windows":
        return DiagnosticCheck("Windows", CheckStatus.OK, "当前系统是 Windows")
    return DiagnosticCheck("Windows", CheckStatus.WARN, f"当前系统是 {system}，桌面框选能力按 Windows 优先设计")


def check_import(module_name: str, label: str, fix: str) -> DiagnosticCheck:
    try:
        importlib.import_module(module_name)
    except ImportError as exc:
        return DiagnosticCheck(label, CheckStatus.MISSING, f"{label} 导入失败：{exc}", fix)
    else:
        return DiagnosticCheck(label, CheckStatus.OK, f"{label} 可用")


def check_env_file(path: Path | str = ".env") -> DiagnosticCheck:
    env_path = Path(path)
    if env_path.exists():
        return DiagnosticCheck(".env", CheckStatus.OK, ".env 已存在")
    return DiagnosticCheck(".env", CheckStatus.MISSING, ".env 不存在", "Copy-Item .env.example .env")


def _enabled(value: str | None) -> bool:
    return (value or "").strip().lower() in {"1", "true", "yes", "on"}


def check_ai_config(environment: Mapping[str, str | None] | None = None) -> DiagnosticCheck:
    values = os.environ if environment is None else environment
    if not _enabled(values.get("ENABLE_AI_ENHANCE")):
        return DiagnosticCheck("AI", CheckStatus.SKIP, "AI 增强未启用")
    missing = [name for name in ("AI_BASE_URL", "AI_API_KEY", "AI_MODEL") if not values.get(name)]
    if missing:
        joined = ", ".join(missing)
        return DiagnosticCheck(
            "AI",
            CheckStatus.MISSING,
            f"AI 配置缺失：{joined}",
            "在 .env 中补齐 AI_BASE_URL、AI_API_KEY、AI_MODEL",
        )
    return DiagnosticCheck("AI", CheckStatus.OK, "AI 增强配置完整")


def collect_checks(env_path: Path | str = ".env") -> list[DiagnosticCheck]:
    ai_environment = dict(dotenv_values(env_path))
    ai_environment.update(os.environ)
    return [
        check_python_version(),
        check_windows(),
        check_import("PySide6", "PySide6", "python -m pip install -e .[ui]"),
        check_import("pynput", "pynput", "python -m pip install -e .[ui]"),
        check_import("PIL", "Pillow", "python -m pip install -e .[ui]"),
        check_import("paddleocr", "PaddleOCR", "python -m pip install -e .[ocr]"),
        check_import("deep_translator", "deep-translator", "python -m pip install -e .[translate]"),
        check_env_file(env_path),
        check_ai_config(ai_environment),
    ]


def format_checks(checks: list[DiagnosticCheck]) -> str:
    lines: list[str] = []
    for check in checks:
        lines.append(f"[{check.status.value}] {check.message}")
        if check.fix:
            lines.append(f"      解决：{check.fix}")
    return "\n".join(lines)
