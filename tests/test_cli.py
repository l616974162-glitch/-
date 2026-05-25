from screen_translator.__main__ import main


def test_doctor_command_prints_checks(capsys):
    exit_code = main(["doctor"])

    output = capsys.readouterr().out
    assert exit_code == 0
    assert "Python" in output
    assert "[" in output


def test_unknown_command_returns_help(capsys):
    exit_code = main(["unknown"])

    output = capsys.readouterr().out
    assert exit_code == 2
    assert "用法" in output
