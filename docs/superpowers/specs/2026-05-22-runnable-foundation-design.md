# 屏幕级 AI 翻译工具：真实跑通基础设施设计

## 背景

当前项目已经具备屏幕框选、OCR、基础翻译、AI 增强和桌面浮层的初步代码骨架。下一阶段不扩展新的翻译能力，而是把项目打磨成一个新用户 clone 后能安装、能启动、能排查问题的 GitHub 项目。

核心目标是“跑得起来、坏得明白”：即使 OCR、AI 或翻译增强依赖缺失，项目也应该给出清晰提示，而不是让用户面对不可理解的崩溃。

## 目标

- 新用户可以先运行健康检查，明确知道当前环境哪些能力可用、哪些缺失。
- 项目默认安装尽量轻量，避免 PaddleOCR/PaddlePaddle 这类重依赖阻塞基础使用。
- 桌面应用在 OCR 缺失时仍能启动，并在用户触发框选时给出安装指引。
- README 从“功能介绍”调整为“如何跑起来”优先。
- 提供可选的一键准备脚本，帮助 Windows 用户完成基础环境准备。

## 非目标

- 不新增新的翻译功能。
- 不做打包安装器。
- 不做首次启动向导 UI。
- 不自动安装系统组件。
- 不自动写入 AI 密钥。
- 不处理商业化分发、账号系统、云同步或自启动。

## 设计

### 1. 依赖分层

调整 `pyproject.toml` 的依赖结构：

- 默认依赖只保留运行健康检查和基础配置所需的轻量依赖。
- `ui` 可选依赖包含 PySide6、pynput、Pillow。
- `ocr` 可选依赖包含 PaddleOCR、paddlepaddle。
- `translate` 可选依赖包含 deep-translator。
- `dev` 可选依赖包含 pytest。

推荐安装路径：

```powershell
python -m pip install -e .[ui,translate]
```

完整 OCR 安装路径：

```powershell
python -m pip install -e .[ui,ocr,translate]
```

这个拆分让用户即使暂时装不上 OCR，也可以运行健康检查、阅读配置状态，并启动桌面壳进行问题定位。

### 2. 健康检查命令

新增命令：

```powershell
python -m screen_translator doctor
```

检查项：

- Python 版本是否符合 `>=3.10`。
- 当前系统是否为 Windows。
- PySide6 是否可导入。
- pynput 是否可导入。
- Pillow 是否可导入。
- PaddleOCR 是否可导入。
- deep-translator 是否可导入。
- `.env` 是否存在。
- `ENABLE_AI_ENHANCE` 是否启用。
- 启用 AI 时，`AI_BASE_URL`、`AI_API_KEY`、`AI_MODEL` 是否完整。

输出风格面向小白用户，使用明确状态和修复建议：

```text
[OK] Python 3.12 可用
[OK] PySide6 可用
[MISSING] PaddleOCR 未安装
          解决：python -m pip install -e .[ocr]
[SKIP] AI 增强未启用
```

健康检查不应因为某项失败而提前退出；它需要尽可能输出完整状态。

### 3. 桌面启动降级

桌面启动流程应尽量避免被可选能力拖垮：

- 缺 PySide6：桌面无法启动是合理的，但命令行要提示安装 `.[ui]`。
- 缺 PaddleOCR：桌面仍能启动；用户框选区域后显示“缺少 OCR 依赖”，并提示运行 doctor 或安装 `.[ocr]`。
- 缺 deep-translator：不阻断流程，继续显示原文和本地词典提示。
- AI 未配置：不报错，只在结果里显示“AI 增强未启用”。
- 快捷键注册失败：主窗口按钮仍然可用，并提示快捷键不可用。

OCR 缺失属于可恢复状态，不应导致应用启动失败。

### 4. 一键准备脚本

新增 `scripts/setup.ps1`，作为可选入口。

脚本职责：

- 创建 `.venv`。
- 升级 pip。
- 安装轻量可运行依赖。
- 根据参数可选安装 OCR 依赖。
- 如果 `.env` 不存在，复制 `.env.example` 到 `.env`。
- 运行 doctor。

脚本边界：

- 不自动填写 AI 密钥。
- 不做系统级修改。
- 不强制安装 OCR。
- 遇到失败时输出下一步建议。

建议参数：

```powershell
.\scripts\setup.ps1
.\scripts\setup.ps1 -WithOcr
```

### 5. README 改造

README 第一屏优先回答“怎么跑起来”，结构调整为：

- 项目一句话介绍。
- 30 秒快速开始。
- 推荐安装方式。
- 完整 OCR 安装方式。
- 健康检查。
- 启动桌面应用。
- AI 配置。
- 常见问题。
- 当前功能范围。

README 需要明确说明 PaddleOCR/PaddlePaddle 首次安装可能较慢，且 OCR 是可选增强依赖。

## 验收标准

- 没装 PaddleOCR 时，项目仍可安装，doctor 能明确提示 OCR 缺失。
- 没装 PaddleOCR 时，桌面应用可以启动，框选后给出 OCR 安装指引。
- 新用户按照 README 可以完成轻量安装并运行 doctor。
- 配置 AI 前后，doctor 都能给出明确状态。
- 快捷键不可用时，用户仍能通过主窗口按钮使用框选入口。
- 自动测试覆盖健康检查结果、配置检查、OCR 缺失降级、AI 配置缺失。

## 实施顺序建议

1. 先调整依赖分层，确保默认安装不会拉取 OCR 重依赖。
2. 再实现 doctor 命令，作为后续安装和排查的统一入口。
3. 然后改造 OCR 初始化和桌面启动降级，避免缺依赖时崩溃。
4. 接着补 `scripts/setup.ps1`。
5. 最后重写 README，并补齐自动测试。

