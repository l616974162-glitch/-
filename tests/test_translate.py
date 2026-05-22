from screen_translator.translate import BasicTranslator


def test_basic_translator_empty_text():
    result = BasicTranslator().translate("  ")

    assert result.provider == "empty"
    assert result.translated_text == ""


def test_basic_translator_local_fallback_for_ui_term():
    result = BasicTranslator().translate("Permission denied")

    assert result.provider in {"local-fallback", "deep-translator"}
    assert "Permission denied" in result.translated_text or "权限" in result.translated_text

