import tomllib
from pathlib import Path


def test_ocr_dependencies_limit_packages_to_supported_major_versions():
    project = tomllib.loads(Path("pyproject.toml").read_text(encoding="utf-8"))
    ocr_dependencies = project["project"]["optional-dependencies"]["ocr"]

    assert "paddleocr>=2.7,<3" in ocr_dependencies
    assert "paddlepaddle>=2.6,<3" in ocr_dependencies
    assert "setuptools>=65" in ocr_dependencies
