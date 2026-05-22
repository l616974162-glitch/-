# 真实跑通基础设施实施计划

> **给执行代理的要求：** 实施本计划时必须使用 `superpowers:subagent-driven-development`（推荐）或 `superpowers:executing-plans`。所有步骤都使用复选框（`- [ ]`）跟踪进度。

**目标：** 让一个新的 Windows 用户 clone 项目后，可以轻量安装、运行健康检查、启动桌面应用，并在缺少 OCR 或 AI 依赖时看到明确修复建议。

**架构：** 把重依赖拆到可选安装组里，新增统一的环境诊断模块，并让桌面应用对缺失的可选能力做降级处理。下一阶段不新增翻译功能，只改善“首次运行、诊断、安装、文档”这条链路。

**技术栈：** Python 3.10+、PySide6、pynput、Pillow、PaddleOCR、python-dotenv、pytest、PowerShell。

---

## 文件结构

- 修改 `pyproject.toml`：把默认依赖改轻，把 UI、OCR、翻译、测试依赖拆成可选组。
- 新建 `src/screen_translator/diagnostics.py`：集中处理 Python、系统、依赖导入、`.env`、AI 配置检查。
- 新建 `src/screen_translator/__main__.py`：支持 `python -m screen_translator doctor`。
- 修改 `src/screen_translator/app.py`：桌面启动时解释缺失 UI 依赖。
- 修改 `src/screen_translator/models.py`：让 OCR 结果可以携带错误信息。
- 修改 `src/screen_translator/ocr.py`：PaddleOCR 缺失时返回可读错误，而不是让应用崩溃。
- 修改 `src/screen_translator/pipeline.py`：OCR 不可用时返回用户可理解的结果卡片。
- 新建 `scripts/setup.ps1`：Windows 可选一键准备脚本。
- 重写 `README.md`：优先说明怎么安装、怎么检查、怎么启动、怎么排错。
- 新增测试文件：覆盖诊断、命令行、OCR 降级、启动错误提示。

---

## 任务 1：拆分默认依赖和可选依赖

**文件：**
- 修改：`pyproject.toml`

- [ ] **步骤 1：调整依赖分组**

把 `pyproject.toml` 中的依赖结构改为：

```toml
[project]
name = "screen-ai-translator"
version = "0.1.0"
description = "Windows screen-level OCR translator with optional AI context cards."
readme = "README.md"
requires-python = ">=3.10"
dependencies = [
    "python-dotenv>=1.0",
]

[project.optional-dependencies]
ui = [
    "PySide6>=6.7",
    "Pillow>=10.0",
    "pynput>=1.7",
]
ocr = [
    "paddleocr>=2.7",
    "paddlepaddle>=2.6",
]
translate = [
    "deep-translator>=1.11",
]
dev = [
    "pytest>=8.0",
]
```

- [ ] **步骤 2：保留命令入口**

确认这个入口仍然存在：

```toml
[project.scripts]
screen-translator = "screen_translator.app:main"
```

- [ ] **步骤 3：验证轻量安装不会拉取重依赖**

运行：

```powershell
python -m pip install -e .[dev]
python -m compileall src tests
```

期望结果：
- 编译通过。
- 基础安装不会安装 PySide6、PaddleOCR、paddlepaddle。

- [ ] **步骤 4：提交**

```powershell
git add pyproject.toml
git commit -m "chore: split optional runtime dependencies"
```

---

## 任务 2：新增统一健康检查模块

**文件：**
- 新建：`src/screen_translator/diagnostics.py`
- 新建测试：`tests/test_diagnostics.py`

- [ ] **步骤 1：先写测试**

创建 `tests/test_diagnostics.py`：

```python
from screen_translator.diagnostics import CheckStatus, check_ai_config, check_env_file


def test_check_env_file_reports_missing(tmp_path):
    result = check_env_file(tmp_path / ".env")

    assert result.status == CheckStatus.MISSING
    assert ".env" in result.message
    assert "Copy-Item .env.example .env" in result.fix


def test_check_env_file_reports_ok(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("ENABLE_AI_ENHANCE=false\n", encoding="utf-8")

    result = check_env_file(env_file)

    assert result.status == CheckStatus.OK


def test_check_ai_config_skip_when_disabled(monkeypatch):
    monkeypatch.setenv("ENABLE_AI_ENHANCE", "false")

    result = check_ai_config()

    assert result.status == CheckStatus.SKIP


def test_check_ai_config_missing_key_when_enabled(monkeypatch):
    monkeypatch.setenv("ENABLE_AI_ENHANCE", "true")
    monkeypatch.setenv("AI_BASE_URL", "https://example.test/v1")
    monkeypatch.delenv("AI_API_KEY", raising=False)
    monkeypatch.setenv("AI_MODEL", "test-model")

    result = check_ai_config()

    assert result.status == CheckStatus.MISSING
    assert "AI_API_KEY" in result.message
```

- [ ] **步骤 2：运行测试，确认当前会失败**

运行：

```powershell
pytest tests/test_diagnostics.py -v
```

期望结果：因为 `screen_translator.diagnostics` 还不存在，测试失败。

- [ ] **步骤 3：实现诊断模块**

创建 `src/screen_translator/diagnostics.py`：

```python
from __future__ import annotations

import importlib.util
import os
import platform
import sys
from dataclasses import dataclass
from enum import Enum
from pathlib import Path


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
    return DiagnosticCheck("Python", CheckStatus.MISSING, "需要 Python 3.10 或更高版本", "安装 Python 3.10+ 后重新创建虚拟环境")


def check_windows() -> DiagnosticCheck:
    system = platform.system()
    if system == "Windows":
        return DiagnosticCheck("Windows", CheckStatus.OK, "当前系统是 Windows")
    return DiagnosticCheck("Windows", CheckStatus.WARN, f"当前系统是 {system}，桌面框选能力按 Windows 优先设计")


def check_import(module_name: str, label: str, fix: str) -> DiagnosticCheck:
    if importlib.util.find_spec(module_name):
        return DiagnosticCheck(label, CheckStatus.OK, f"{label} 可用")
    return DiagnosticCheck(label, CheckStatus.MISSING, f"{label} 未安装", fix)


def check_env_file(path: Path | str = ".env") -> DiagnosticCheck:
    env_path = Path(path)
    if env_path.exists():
        return DiagnosticCheck(".env", CheckStatus.OK, ".env 已存在")
    return DiagnosticCheck(".env", CheckStatus.MISSING, ".env 不存在", "Copy-Item .env.example .env")


def _enabled(value: str | None) -> bool:
    return (value or "").strip().lower() in {"1", "true", "yes", "on"}


def check_ai_config() -> DiagnosticCheck:
    if not _enabled(os.getenv("ENABLE_AI_ENHANCE")):
        return DiagnosticCheck("AI", CheckStatus.SKIP, "AI 增强未启用")
    missing = [name for name in ("AI_BASE_URL", "AI_API_KEY", "AI_MODEL") if not os.getenv(name)]
    if missing:
        joined = ", ".join(missing)
        return DiagnosticCheck("AI", CheckStatus.MISSING, f"AI 配置缺失：{joined}", "在 .env 中补齐 AI_BASE_URL、AI_API_KEY、AI_MODEL")
    return DiagnosticCheck("AI", CheckStatus.OK, "AI 增强配置完整")


def collect_checks(env_path: Path | str = ".env") -> list[DiagnosticCheck]:
    return [
        check_python_version(),
        check_windows(),
        check_import("PySide6", "PySide6", "python -m pip install -e .[ui]"),
        check_import("pynput", "pynput", "python -m pip install -e .[ui]"),
        check_import("PIL", "Pillow", "python -m pip install -e .[ui]"),
        check_import("paddleocr", "PaddleOCR", "python -m pip install -e .[ocr]"),
        check_import("deep_translator", "deep-translator", "python -m pip install -e .[translate]"),
        check_env_file(env_path),
        check_ai_config(),
    ]


def format_checks(checks: list[DiagnosticCheck]) -> str:
    lines: list[str] = []
    for check in checks:
        lines.append(f"[{check.status.value}] {check.message}")
        if check.fix:
            lines.append(f"      解决：{check.fix}")
    return "\n".join(lines)
```

- [ ] **步骤 4：运行诊断模块测试**

运行：

```powershell
pytest tests/test_diagnostics.py -v
```

期望结果：全部通过。

- [ ] **步骤 5：提交**

```powershell
git add src/screen_translator/diagnostics.py tests/test_diagnostics.py
git commit -m "feat: add environment diagnostics"
```

---

## 任务 3：新增 `python -m screen_translator doctor`

**文件：**
- 新建：`src/screen_translator/__main__.py`
- 新建测试：`tests/test_cli.py`

- [ ] **步骤 1：先写命令行测试**

创建 `tests/test_cli.py`：

```python
from screen_translator.__main__ import main


def test_doctor_command_prints_checks(capsys):
    exit_code = main(["doctor"])

    output = capsys.readouterr().out
    assert exit_code == 0
    assert "Python" in output
    assert "[" in output


def test_unknown_command_returns_help(capsys):
    exit_code = main(["unknown"])

    output = capsys.readouterr().out
    assert exit_code == 2
    assert "用法" in output
```

- [ ] **步骤 2：运行测试，确认当前会失败**

运行：

```powershell
pytest tests/test_cli.py -v
```

期望结果：因为 `screen_translator.__main__` 还不存在，测试失败。

- [ ] **步骤 3：实现命令入口**

创建 `src/screen_translator/__main__.py`：

```python
from __future__ import annotations

import sys

from .diagnostics import collect_checks, format_checks


USAGE = "用法：python -m screen_translator doctor"


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if args == ["doctor"]:
        print(format_checks(collect_checks()))
        return 0
    print(USAGE)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
```

- [ ] **步骤 4：运行命令行测试**

运行：

```powershell
pytest tests/test_cli.py tests/test_diagnostics.py -v
```

期望结果：全部通过。

- [ ] **步骤 5：手动验证 doctor 命令**

运行：

```powershell
python -m screen_translator doctor
```

期望结果：输出 Python、Windows、PySide6、pynput、Pillow、PaddleOCR、deep-translator、`.env`、AI 状态。

- [ ] **步骤 6：提交**

```powershell
git add src/screen_translator/__main__.py tests/test_cli.py
git commit -m "feat: add doctor command"
```

---

## 任务 4：让 OCR 缺失变成可恢复状态

**文件：**
- 修改：`src/screen_translator/models.py`
- 修改：`src/screen_translator/ocr.py`
- 修改：`src/screen_translator/pipeline.py`
- 修改测试：`tests/test_pipeline.py`

- [ ] **步骤 1：先写 OCR 缺失测试**

追加到 `tests/test_pipeline.py`：

```python
from screen_translator.models import OcrResult


class MissingOcrEngine:
    def recognize(self, image):
        return OcrResult(
            text="",
            confidence=0.0,
            error_message="PaddleOCR 未安装。请运行 python -m pip install -e .[ocr]",
        )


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
```

- [ ] **步骤 2：运行测试，确认当前会失败**

运行：

```powershell
pytest tests/test_pipeline.py::test_pipeline_reports_missing_ocr_without_crashing -v
```

期望结果：`OcrResult` 还不支持 `error_message`，测试失败。

- [ ] **步骤 3：扩展 OCR 结果模型**

修改 `src/screen_translator/models.py` 中的 `OcrResult`：

```python
@dataclass(frozen=True)
class OcrResult:
    text: str
    confidence: float = 0.0
    error_message: str = ""

    @property
    def has_text(self) -> bool:
        return bool(self.text.strip())

    @property
    def is_available(self) -> bool:
        return not self.error_message
```

- [ ] **步骤 4：PaddleOCR 缺失时返回错误结果**

修改 `src/screen_translator/ocr.py` 中的 `recognize`：

```python
    def recognize(self, image: Image.Image | str | Path) -> OcrResult:
        try:
            engine = self._get_engine()
        except RuntimeError as exc:
            return OcrResult("", 0.0, str(exc))
        result = engine.ocr(image, cls=True)
```

同时确认 `_get_engine` 中缺依赖时抛出的信息是：

```python
raise RuntimeError("PaddleOCR 未安装。请运行 python -m pip install -e .[ocr]") from exc
```

- [ ] **步骤 5：在 pipeline 中展示可读降级结果**

在 `src/screen_translator/pipeline.py` 中的空 OCR 分支前增加：

```python
        if ocr.error_message:
            translation = type(translation)(
                source_text=ocr.text,
                translated_text="",
                provider="ocr-unavailable",
                note=ocr.error_message,
            )
            context = fallback_context("")
            context = type(context)(
                content_type="unknown",
                summary="OCR 依赖不可用，尚未识别屏幕文字。",
                action_advice=f"{ocr.error_message}\n也可以运行 python -m screen_translator doctor 查看环境状态。",
                tone="",
                error_explanation="",
                reply_suggestions=[],
            )
            return ScreenTranslation(ocr, translation, context, ai_enabled=False)
```

- [ ] **步骤 6：运行 pipeline 测试**

运行：

```powershell
pytest tests/test_pipeline.py -v
```

期望结果：全部通过。

- [ ] **步骤 7：提交**

```powershell
git add src/screen_translator/models.py src/screen_translator/ocr.py src/screen_translator/pipeline.py tests/test_pipeline.py
git commit -m "feat: degrade gracefully when OCR is missing"
```

---

## 任务 5：桌面启动时解释缺失 UI 依赖

**文件：**
- 修改：`src/screen_translator/app.py`
- 新建测试：`tests/test_app.py`

- [ ] **步骤 1：先写启动错误提示测试**

创建 `tests/test_app.py`：

```python
from screen_translator.app import format_startup_error


def test_format_startup_error_for_missing_pyside():
    message = format_startup_error(ModuleNotFoundError("No module named 'PySide6'"))

    assert "PySide6" in message
    assert "python -m pip install -e .[ui]" in message
```

- [ ] **步骤 2：运行测试，确认当前会失败**

运行：

```powershell
pytest tests/test_app.py -v
```

期望结果：`format_startup_error` 还不存在，测试失败。

- [ ] **步骤 3：增加启动错误格式化函数**

修改 `src/screen_translator/app.py`：

```python
def format_startup_error(exc: Exception) -> str:
    text = str(exc)
    if isinstance(exc, ModuleNotFoundError) and "PySide6" in text:
        return "桌面 UI 依赖 PySide6 未安装。请运行：python -m pip install -e .[ui]"
    return f"应用启动失败：{exc}"
```

- [ ] **步骤 4：在 main 中捕获启动错误**

修改 `src/screen_translator/app.py` 中的 `main`：

```python
def main() -> int:
    try:
        pipeline, capture, hotkey = build_pipeline()

        def on_select(region):
            image = capture.grab(region)
            return pipeline.run(image)

        return run_desktop_app(on_select, hotkey)
    except ModuleNotFoundError as exc:
        print(format_startup_error(exc), file=sys.stderr)
        return 1
```

- [ ] **步骤 5：运行 app 测试**

运行：

```powershell
pytest tests/test_app.py -v
```

期望结果：全部通过。

- [ ] **步骤 6：提交**

```powershell
git add src/screen_translator/app.py tests/test_app.py
git commit -m "feat: explain missing desktop dependencies"
```

---

## 任务 6：新增 Windows 一键准备脚本

**文件：**
- 新建：`scripts/setup.ps1`

- [ ] **步骤 1：创建脚本**

创建 `scripts/setup.ps1`：

```powershell
param(
    [switch]$WithOcr
)

$ErrorActionPreference = "Stop"

Write-Host "== Screen AI Translator setup =="

if (-not (Test-Path ".venv")) {
    Write-Host "Creating virtual environment..."
    python -m venv .venv
}

$Python = ".\.venv\Scripts\python.exe"
if (-not (Test-Path $Python)) {
    throw "Virtual environment Python not found at $Python"
}

Write-Host "Upgrading pip..."
& $Python -m pip install -U pip

Write-Host "Installing lightweight runtime..."
& $Python -m pip install -e ".[ui,translate]"

if ($WithOcr) {
    Write-Host "Installing OCR dependencies. This may take several minutes..."
    & $Python -m pip install -e ".[ocr]"
} else {
    Write-Host "Skipping OCR dependencies. Run .\scripts\setup.ps1 -WithOcr when you are ready."
}

if (-not (Test-Path ".env") -and (Test-Path ".env.example")) {
    Copy-Item ".env.example" ".env"
    Write-Host "Created .env from .env.example"
}

Write-Host "Running health check..."
& $Python -m screen_translator doctor
```

- [ ] **步骤 2：验证脚本语法和基础流程**

运行：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\setup.ps1
```

期望结果：
- 创建 `.venv`。
- 安装轻量依赖。
- 如果没有 `.env`，从 `.env.example` 复制。
- 最后打印 doctor 输出。

- [ ] **步骤 3：提交**

```powershell
git add scripts/setup.ps1
git commit -m "chore: add Windows setup helper"
```

---

## 任务 7：重写 README，优先说明首次运行

**文件：**
- 修改：`README.md`

- [ ] **步骤 1：替换 README 结构**

把 `README.md` 改为以下结构：

````markdown
# 屏幕级 AI 翻译工具

按快捷键框选屏幕任意区域，识别屏幕文字，并显示译文、要点和情境理解卡片。

## 30 秒快速开始

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -U pip
python -m pip install -e .[ui,translate]
python -m screen_translator doctor
python -m screen_translator.app
```

## 完整 OCR 安装

```powershell
python -m pip install -e .[ui,ocr,translate]
python -m screen_translator doctor
```

PaddleOCR 和 paddlepaddle 首次安装可能较慢。如果 OCR 安装失败，先运行轻量安装和 doctor，确认其他能力可用。

## 一键准备

```powershell
.\scripts\setup.ps1
.\scripts\setup.ps1 -WithOcr
```

## 健康检查

```powershell
python -m screen_translator doctor
```

doctor 会检查 Python、Windows、桌面 UI、截图、OCR、翻译后端、`.env` 和 AI 配置。

## AI 增强配置

复制 `.env.example` 为 `.env`，填写 OpenAI 兼容接口：

```dotenv
AI_BASE_URL=https://api.openai.com/v1
AI_API_KEY=你的密钥
AI_MODEL=gpt-4o-mini
TARGET_LANGUAGE=zh-CN
ENABLE_AI_ENHANCE=true
GLOBAL_HOTKEY=<ctrl>+<shift>+t
```

## 常见问题

### PaddleOCR 未安装

运行：

```powershell
python -m pip install -e .[ocr]
python -m screen_translator doctor
```

### PySide6 未安装

运行：

```powershell
python -m pip install -e .[ui]
```

### AI 增强未启用

这是正常状态。基础 OCR 和翻译流程仍可使用；填写 `.env` 并设置 `ENABLE_AI_ENHANCE=true` 后会启用情境卡片增强。

## 当前范围

已包含：框选、OCR、基础翻译降级、AI 情境卡片、技术错误解释、聊天语气分析、迷你气泡。

暂不包含：原位替换预览、连续区域监听、截图问答、打包安装器、自启动、账号系统、云同步。
````

- [ ] **步骤 2：验证 README 是 UTF-8 且包含关键命令**

运行：

```powershell
@'
from pathlib import Path
text = Path("README.md").read_text(encoding="utf-8")
assert "屏幕级 AI 翻译工具" in text
assert "python -m screen_translator doctor" in text
print("README ok")
'@ | python -
```

期望结果：输出 `README ok`。

- [ ] **步骤 3：提交**

```powershell
git add README.md
git commit -m "docs: rewrite first-run guide"
```

---

## 任务 8：最终验证

**文件：**
- 不新增文件。

- [ ] **步骤 1：运行重点测试**

运行：

```powershell
pytest tests/test_diagnostics.py tests/test_cli.py tests/test_pipeline.py tests/test_app.py -v
```

期望结果：全部通过。

- [ ] **步骤 2：运行完整测试**

运行：

```powershell
pytest -v
```

期望结果：全部通过。

- [ ] **步骤 3：运行编译检查**

运行：

```powershell
python -m compileall src tests
```

期望结果：编译通过。

- [ ] **步骤 4：手动运行 doctor**

运行：

```powershell
python -m screen_translator doctor
```

期望结果：
- 命令退出码为 0。
- 输出所有检查项。
- 缺失的可选依赖显示为 `[MISSING]`，并附带安装建议。

- [ ] **步骤 5：提交最终修正**

如果验证过程中产生了小修正，提交：

```powershell
git add .
git commit -m "test: verify runnable foundation"
```

如果没有产生修正，这一步跳过。

---

## 自检

- 规格覆盖：依赖分层、doctor 命令、OCR 缺失降级、桌面启动提示、一键脚本、README 重写和测试均已覆盖。
- 占位检查：计划中没有未定义的实现空洞。
- 类型一致性：`DiagnosticCheck`、`CheckStatus`、`OcrResult.error_message`、`format_startup_error`、`main(argv)` 都在使用前定义。

