from screen_translator.diagnostics import CheckStatus, check_ai_config, check_env_file, check_import, collect_checks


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


def test_collect_checks_reads_ai_config_from_env_file(tmp_path, monkeypatch):
    for name in ("ENABLE_AI_ENHANCE", "AI_BASE_URL", "AI_API_KEY", "AI_MODEL"):
        monkeypatch.delenv(name, raising=False)
    env_file = tmp_path / ".env"
    env_file.write_text(
        "ENABLE_AI_ENHANCE=true\n"
        "AI_BASE_URL=https://example.test/v1\n"
        "AI_API_KEY=secret\n"
        "AI_MODEL=test-model\n",
        encoding="utf-8",
    )

    result = collect_checks(env_file)[-1]

    assert result.status == CheckStatus.OK


def test_check_import_reports_import_failure(monkeypatch):
    def fail_to_import(name):
        raise ModuleNotFoundError("No module named 'setuptools'")

    monkeypatch.setattr("screen_translator.diagnostics.importlib.import_module", fail_to_import)

    result = check_import("paddleocr", "PaddleOCR", "install fix")

    assert result.status == CheckStatus.MISSING
    assert "导入失败" in result.message
    assert result.fix == "install fix"
