from screen_translator import app
from screen_translator.app import format_startup_error


def test_format_startup_error_for_missing_pyside():
    message = format_startup_error(ModuleNotFoundError("No module named 'PySide6'"))

    assert "PySide6" in message
    assert "python -m pip install -e .[ui]" in message


def test_format_startup_error_for_missing_pillow():
    message = format_startup_error(ModuleNotFoundError("No module named 'PIL'"))

    assert "Pillow" in message
    assert "python -m pip install -e .[ui]" in message


def test_main_prints_missing_ui_dependency_hint(monkeypatch, capsys):
    def fail_to_build():
        raise ModuleNotFoundError("No module named 'PySide6'")

    monkeypatch.setattr(app, "build_pipeline", fail_to_build)

    exit_code = app.main()

    assert exit_code == 1
    assert "python -m pip install -e .[ui]" in capsys.readouterr().err
