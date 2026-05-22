from __future__ import annotations

import json
import re
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any

from .config import AppConfig
from .models import ContextCard, TranslationResult


@dataclass
class OpenAICompatibleClient:
    config: AppConfig
    timeout_seconds: int = 30

    def chat_json(self, messages: list[dict[str, str]]) -> dict[str, Any]:
        url = f"{self.config.ai_base_url}/chat/completions"
        payload = {
            "model": self.config.ai_model,
            "messages": messages,
            "temperature": 0.2,
            "response_format": {"type": "json_object"},
        }
        data = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            url,
            data=data,
            headers={
                "Authorization": f"Bearer {self.config.ai_api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout_seconds) as response:
                body = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="ignore")
            raise RuntimeError(f"AI 请求失败：HTTP {exc.code} {detail}") from exc
        except Exception as exc:
            raise RuntimeError(f"AI 请求失败：{exc}") from exc

        content = body["choices"][0]["message"]["content"]
        return _parse_json_object(content)


def _parse_json_object(content: str) -> dict[str, Any]:
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", content, re.S)
        if not match:
            raise
        return json.loads(match.group(0))


class AIEnhancer:
    def __init__(self, client: OpenAICompatibleClient):
        self.client = client

    def enhance(self, source_text: str, translation: TranslationResult) -> tuple[TranslationResult, ContextCard]:
        response = self.client.chat_json(
            [
                {
                    "role": "system",
                    "content": (
                        "你是屏幕级翻译助手。请输出严格 JSON，不要 Markdown。"
                        "字段：translated_text, content_type, summary, action_advice, tone, "
                        "error_explanation, reply_suggestions。content_type 只能是 "
                        "error/dialog/article/chat/email/ui/unknown。reply_suggestions 是字符串数组。"
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"目标语言：{self.client.config.target_language}\n"
                        f"OCR 原文：\n{source_text}\n\n"
                        f"基础译文：\n{translation.translated_text}\n\n"
                        "请给自然译文、要点、情境类型、行动建议。若像技术错误，请解释原因和下一步；"
                        "若像聊天消息，请判断语气并给 2 条回复建议。"
                    ),
                },
            ]
        )

        enhanced_translation = TranslationResult(
            source_text=source_text,
            translated_text=str(response.get("translated_text") or translation.translated_text),
            provider="ai-enhanced",
            note=translation.note,
        )
        card = ContextCard(
            content_type=_content_type(response.get("content_type")),
            summary=str(response.get("summary") or ""),
            action_advice=str(response.get("action_advice") or ""),
            tone=str(response.get("tone") or ""),
            error_explanation=str(response.get("error_explanation") or ""),
            reply_suggestions=[str(item) for item in response.get("reply_suggestions") or []],
        )
        return enhanced_translation, card


def _content_type(value: Any) -> str:
    allowed = {"error", "dialog", "article", "chat", "email", "ui", "unknown"}
    normalized = str(value or "unknown").strip().lower()
    return normalized if normalized in allowed else "unknown"


def fallback_context(text: str) -> ContextCard:
    lower = text.lower()
    if any(token in lower for token in ["error", "exception", "failed", "traceback", "denied"]):
        return ContextCard(
            content_type="error",
            summary="这段内容看起来像错误或失败提示。",
            action_advice="建议先关注错误类型、失败对象和最后一行提示；配置 AI 后可获得更具体的排查建议。",
            error_explanation="本地模式只能做粗略判断，未调用 AI 深度分析。",
        )
    if any(token in lower for token in ["hi", "hello", "thanks", "please", "could you"]):
        return ContextCard(
            content_type="chat",
            summary="这段内容可能是聊天或沟通消息。",
            action_advice="配置 AI 后可分析语气并生成回复建议。",
            tone="本地模式无法可靠判断语气。",
        )
    return ContextCard(
        content_type="unknown",
        summary="已完成 OCR 和基础翻译流程。",
        action_advice="配置 AI 后可获得要点总结、情境判断和行动建议。",
    )

