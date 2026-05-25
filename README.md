# 屏幕级 AI 翻译工具

## 当前状态

本项目仍在开发中，功能尚未完善：

- OCR 与 AI 增强功能仍在验证和完善中。
- 截图扫描位置存在问题。
- UI 正在优化。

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
