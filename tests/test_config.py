from screen_translator.config import load_config


def test_load_config_from_env_file(tmp_path, monkeypatch):
    monkeypatch.delenv("AI_API_KEY", raising=False)
    env_file = tmp_path / ".env"
    env_file.write_text(
        "AI_BASE_URL=https://example.test/v1\n"
        "AI_API_KEY=secret\n"
        "AI_MODEL=test-model\n"
        "TARGET_LANGUAGE=zh-CN\n"
        "ENABLE_AI_ENHANCE=true\n",
        encoding="utf-8",
    )

    config = load_config(env_file)

    assert config.ai_base_url == "https://example.test/v1"
    assert config.ai_api_key == "secret"
    assert config.ai_ready is True

