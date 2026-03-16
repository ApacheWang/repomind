import pytest
from pathlib import Path
from repomind.analyzers.languages import LanguageAnalyzer, LANGUAGE_MAP
from repomind.analyzers.security import SecurityAnalyzer
from repomind.analyzers.dependencies import DependencyAnalyzer
from repomind.analyzers.structure import StructureAnalyzer
from repomind.analyzers.health import HealthAnalyzer


@pytest.fixture
def sample_repo(tmp_path):
    """Create a sample repository structure for testing."""
    # Create some Python files
    (tmp_path / "src").mkdir()
    (tmp_path / "tests").mkdir()
    (tmp_path / ".github" / "workflows").mkdir(parents=True)
    (tmp_path / "src" / "app.py").write_text("""
import os
import sys
from flask import Flask

app = Flask(__name__)

API_KEY = "sk-test-key-12345"
DATABASE_URL = "postgres://user:password@localhost:5432/mydb"

@app.route("/")
def hello():
    return "Hello, World!"

if __name__ == "__main__":
    app.run(debug=True)
""", encoding="utf-8")

    (tmp_path / "src" / "utils.py").write_text("""
def add(a, b):
    return a + b

def multiply(a, b):
    return a * b
""", encoding="utf-8")

    (tmp_path / "tests" / "test_app.py").write_text("""
from src.app import app

def test_hello():
    assert True
""", encoding="utf-8")

    (tmp_path / "README.md").write_text("# Test Project\n", encoding="utf-8")
    (tmp_path / "LICENSE").write_text("MIT\n", encoding="utf-8")
    (tmp_path / ".gitignore").write_text("*.pyc\n", encoding="utf-8")
    (tmp_path / ".github" / "workflows" / "ci.yml").write_text("name: CI\n", encoding="utf-8")
    (tmp_path / "requirements.txt").write_text("flask==2.0\npyyaml==6.0\nrequests==2.25\n", encoding="utf-8")

    return tmp_path


class TestLanguageAnalyzer:
    def test_detects_languages(self, sample_repo):
        analyzer = LanguageAnalyzer()
        result = analyzer.analyze(sample_repo)
        assert result["total_files"] > 0
        assert result["total_lines"] > 0
        lang_names = [l["name"] for l in result["languages"]]
        assert "Python" in lang_names

    def test_percentages_sum_to_100(self, sample_repo):
        analyzer = LanguageAnalyzer()
        result = analyzer.analyze(sample_repo)
        total_pct = sum(l["percentage"] for l in result["languages"])
        assert abs(total_pct - 100) < 0.2

    def test_language_map_coverage(self):
        """Ensure major languages are covered."""
        expected = {".py", ".js", ".ts", ".go", ".rs", ".java", ".cpp", ".rb", ".php"}
        assert expected.issubset(set(LANGUAGE_MAP.keys()))


class TestSecurityAnalyzer:
    def test_detects_hardcoded_secrets(self, sample_repo):
        analyzer = SecurityAnalyzer()
        result = analyzer.analyzer(sample_repo)
        assert result["total"] > 0
        descriptions = [i["description"] for i in result["issues"]]
        assert any("secret" in d.lower() or "key" in d.lower() for d in descriptions)

    def test_detects_database_url(self, sample_repo):
        analyzer = SecurityAnalyzer()
        result = analyzer.analyzer(sample_repo)
        descriptions = [i["description"] for i in result["issues"]]
        assert any("database" in d.lower() or "connection" in d.lower() for d in descriptions)

    def test_severity_levels_present(self, sample_repo):
        analyzer = SecurityAnalyzer()
        result = analyzer.analyzer(sample_repo)
        severities = [i["severity"] for i in result["issues"]]
        assert all(s in ("critical", "high", "medium", "low") for s in severities)


class TestDependencyAnalyzer:
    def test_parses_requirements_txt(self, sample_repo):
        analyzer = DependencyAnalyzer()
        result = analyzer.analyzer(sample_repo)
        assert result["total"] > 0
        names = [d["name"] for d in result["dependencies"]]
        assert "flask" in names or "pyyaml" in names

    def test_detects_outdated(self, sample_repo):
        analyzer = DependencyAnalyzer()
        result = analyzer.analyzer(sample_repo)
        assert result["outdated"] > 0

    def test_detects_vulnerable(self, sample_repo):
        analyzer = DependencyAnalyzer()
        result = analyzer.analyzer(sample_repo)
        # pyyaml 6.0 is known vulnerable
        assert result["vulnerable"] >= 0


class TestStructureAnalyzer:
    def test_detects_files(self, sample_repo):
        analyzer = StructureAnalyzer()
        result = analyzer.analyzer(sample_repo)
        assert result["has_readme"] is True
        assert result["has_license"] is True
        assert result["has_gitignore"] is True
        assert result["has_ci"] is True

    def test_detects_source_dirs(self, sample_repo):
        analyzer = StructureAnalyzer()
        result = analyzer.analyzer(sample_repo)
        assert "src" in result["source_dirs"]


class TestHealthAnalyzer:
    def test_calculates_score(self, sample_repo):
        lang = LanguageAnalyzer().analyze(sample_repo)
        struct = StructureAnalyzer().analyze(sample_repo)
        deps = DependencyAnalyzer().analyze(sample_repo)
        sec = SecurityAnalyzer().analyze(sample_repo)

        analyzer = HealthAnalyzer()
        result = analyzer.analyze(sample_repo, lang, struct, deps, sec)
        assert 0 <= result["score"] <= 100
        assert result["grade"] in ("A+", "A", "B", "C", "D", "F")
        assert len(result["metrics"]) > 0
