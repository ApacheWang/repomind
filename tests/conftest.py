"""Test fixtures and helpers."""
import pytest
from pathlib import Path


@pytest.fixture
def empty_repo(tmp_path):
    """Create an empty repository."""
    return tmp_path


@pytest.fixture
def python_only_repo(tmp_path):
    """Create a Python-only repository."""
    (tmp_path / "main.py").write_text('print("hello")\n', encoding="utf-8")
    (tmp_path / "utils.py").write_text('def add(a, b): return a + b\n', encoding="utf-8")
    return tmp_path
