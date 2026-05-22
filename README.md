# 屏幕级 AI 翻译工具

一个 Windows 桌面个人项目：按快捷键框选屏幕任意区域，识别屏幕文字并显示译文、要点和情境理解卡片。没有 AI API 时也可以运行基础 OCR 流程；配置 OpenAI 兼容接口后，会启用情境判断、要点总结、技术错误解释和聊天语气分析。

## 功能

- 全局快捷键框选屏幕区域，默认 `<ctrl>+<shift>+t`
- PaddleOCR 识别屏幕文字
- 迷你浮层展示译文，点击展开详情
- 可选 AI 增强：内容类型、要点、行动建议、语气解释
- 配置使用 `.env`，兼容 OpenAI 格式接口

## 安装

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -U pip
python -m pip install -e .[dev,translate]
```

首次安装 PaddleOCR/PaddlePaddle 可能较慢。如果只想跑单元测试，可以先安装开发依赖：

```powershell
python -m pip install -e .[dev]
```

## 配置 AI 增强

复制 `.env.example` 为 `.env`，按你的模型服务填写：

```dotenv
AI_BASE_URL=https://api.openai.com/v1
AI_API_KEY=你的密钥
AI_MODEL=gpt-4o-mini
TARGET_LANGUAGE=zh-CN
ENABLE_AI_ENHANCE=true
GLOBAL_HOTKEY=<ctrl>+<shift>+t
```

`AI_BASE_URL` 支持 OpenAI 兼容接口，例如 OpenAI、DeepSeek、硅基流动等服务。

## 运行

```powershell
python -m screen_translator.app
```

启动后窗口会最小化到托盘。按快捷键后拖拽框选屏幕区域，识别完成后会在附近显示结果浮层。也可以在主窗口点击“开始框选”。

## 当前范围

第一版聚焦“可演示、可自用”：

- 已包含：框选、OCR、基础翻译降级、AI 情境卡片、技术错误解释、聊天语气分析、迷你气泡。
- 暂不包含：原位替换预览、连续区域监听、截图问答、打包安装器、自启动、账号系统、云同步。

## 测试

```powershell
pytest
```

