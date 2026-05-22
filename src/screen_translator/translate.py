from __future__ import annotations

from dataclasses import dataclass

from .models import TranslationResult


COMMON_UI_TERMS = {
    "ok": "确定",
    "cancel": "取消",
    "apply": "应用设置",
    "retry": "重试",
    "ignore": "忽略",
    "permission denied": "权限被拒绝",
    "access denied": "访问被拒绝",
    "not found": "未找到",
    "failed": "失败",
    "warning": "警告",
    "error": "错误",
}


@dataclass
class BasicTranslator:
    target_language: str = "zh-CN"

    def translate(self, text: str) -> TranslationResult:
        clean_text = text.strip()
        if not clean_text:
            return TranslationResult(text, "", "empty", "没有识别到可翻译文本。")

        online = self._try_deep_translator(clean_text)
        if online:
            return TranslationResult(clean_text, online, "deep-translator")

        local = self._local_hint(clean_text)
        note = "未安装可用的免费翻译后端，已显示原文和本地词典提示。配置 AI 后可获得完整译文。"
        return TranslationResult(clean_text, local, "local-fallback", note)

    def _try_deep_translator(self, text: str) -> str:
        try:
            from deep_translator import GoogleTranslator
        except ImportError:
            return ""

        try:
            return GoogleTranslator(source="auto", target=self._target_code()).translate(text)
        except Exception:
            return ""

    def _target_code(self) -> str:
        return "zh-CN" if self.target_language.lower().startswith("zh") else self.target_language

    def _local_hint(self, text: str) -> str:
        lower = text.lower()
        hits = [zh for key, zh in COMMON_UI_TERMS.items() if key in lower]
        if hits:
            return f"{text}\n\n本地词典提示：{'、'.join(dict.fromkeys(hits))}"
        return text

