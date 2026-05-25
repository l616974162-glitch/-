from screen_translator.models import ContextCard, OcrResult, ScreenTranslation, TranslationResult
from screen_translator.ui import (
    APP_STYLESHEET,
    NOTICE_DOCUMENT_STYLESHEET,
    RESULT_DOCUMENT_STYLESHEET,
    render_notice,
    render_result,
)


def example_result() -> ScreenTranslation:
    return ScreenTranslation(
        ocr=OcrResult("Access denied.", 0.98),
        translation=TranslationResult("Access denied.", "权限不足，请请求访问权限。", "local"),
        context=ContextCard(
            content_type="error",
            summary="访问被拒绝",
            action_advice="联系管理员申请访问权限。",
            tone="正式",
            error_explanation="权限不足",
            reply_suggestions=["请为我开通访问权限。"],
        ),
        ai_enabled=True,
    )


def test_paper_note_styles_expose_preview_palette_and_components():
    assert "#faf5ea" in APP_STYLESHEET
    assert "#955a38" in APP_STYLESHEET
    assert "QPushButton#primaryButton" in APP_STYLESHEET
    assert "QFrame#shortcutCard" in APP_STYLESHEET
    assert "#cf9d5f" in RESULT_DOCUMENT_STYLESHEET


def test_result_document_uses_paper_note_sections_without_hiding_real_data():
    document = render_result(example_result())

    assert 'class="translation"' in document
    assert 'class="advice"' in document
    assert 'class="detail-button"' in document
    assert "权限不足，请请求访问权限。" in document
    assert "联系管理员申请访问权限。" in document
    assert "Access denied." in document


def test_small_selection_notice_uses_paper_note_document():
    document = render_notice("未识别到有效区域", "框选区域太小，请重新选择。")

    assert "#955a38" in NOTICE_DOCUMENT_STYLESHEET
    assert 'class="notice-title"' in document
    assert 'class="notice-message"' in document
    assert "框选区域太小，请重新选择。" in document
