from screen_translator.ai import AIEnhancer
from screen_translator.models import TranslationResult


class FakeClient:
    config = type("Config", (), {"target_language": "zh-CN"})()

    def chat_json(self, messages):
        return {
            "translated_text": "权限被拒绝。",
            "content_type": "error",
            "summary": "这是权限错误。",
            "action_advice": "检查权限或以管理员运行。",
            "tone": "",
            "error_explanation": "当前用户没有访问权限。",
            "reply_suggestions": [],
        }


def test_ai_enhancer_maps_openai_compatible_json():
    translation = TranslationResult("Permission denied", "Permission denied", "local-fallback")
    enhanced, card = AIEnhancer(FakeClient()).enhance("Permission denied", translation)

    assert enhanced.translated_text == "权限被拒绝。"
    assert card.content_type == "error"
    assert "管理员" in card.action_advice

