"""
Language detection and analysis.
"""
import os
from pathlib import Path
from collections import defaultdict
from typing import List, Dict

# Language definitions: extensions -> language name
LANGUAGE_MAP = {
    ".py": "Python",
    ".js": "JavaScript",
    ".jsx": "JavaScript",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
    ".java": "Java",
    ".kt": "Kotlin",
    ".go": "Go",
    ".rs": "Rust",
    ".c": "C",
    ".h": "C",
    ".cpp": "C++",
    ".cc": "C++",
    ".cxx": "C++",
    ".hpp": "C++",
    ".cs": "C#",
    ".rb": "Ruby",
    ".php": "PHP",
    ".swift": "Swift",
    ".m": "Objective-C",
    ".mm": "Objective-C++",
    ".scala": "Scala",
    ".r": "R",
    ".R": "R",
    ".jl": "Julia",
    ".lua": "Lua",
    ".vim": "Vim script",
    ".sh": "Shell",
    ".bash": "Shell",
    ".zsh": "Shell",
    ".fish": "Shell",
    ".ps1": "PowerShell",
    ".bat": "Batch",
    ".cmd": "Batch",
    ".html": "HTML",
    ".htm": "HTML",
    ".css": "CSS",
    ".scss": "SCSS",
    ".sass": "SCSS",
    ".less": "LESS",
    ".json": "JSON",
    ".yaml": "YAML",
    ".yml": "YAML",
    ".toml": "TOML",
    ".xml": "XML",
    ".sql": "SQL",
    ".md": "Markdown",
    ".rst": "reStructuredText",
    ".tex": "LaTeX",
    ".dockerfile": "Dockerfile",
    ".vue": "Vue",
    ".svelte": "Svelte",
    ".dart": "Dart",
    ".ex": "Elixir",
    ".exs": "Elixir",
    ".erl": "Erlang",
    ".hs": "Haskell",
    ".ml": "OCaml",
    ".clj": "Clojure",
    ".fs": "F#",
    ".zig": "Zig",
    ".nim": "Nim",
    ".v": "V",
    ".wasm": "WebAssembly",
    ".proto": "Protocol Buffer",
    ".graphql": "GraphQL",
    ".tf": "HCL",
    ".hcl": "HCL",
}

# Binary / non-text extensions to skip
BINARY_EXTENSIONS = {
    ".png", ".jpg", ".jpeg", ".gif", ".bmp", ".ico", ".svg", ".webp",
    ".mp3", ".mp4", ".avi", ".mov", ".mkv", ".flv", ".wav",
    ".zip", ".tar", ".gz", ".bz2", ".xz", ".7z", ".rar",
    ".exe", ".dll", ".so", ".dylib", ".o", ".a", ".lib",
    ".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx",
    ".class", ".pyc", ".pyo", ".jar", ".war", ".egg",
    ".ttf", ".otf", ".woff", ".woff2", ".eot",
    ".db", ".sqlite", ".sqlite3",
    ".bin", ".dat", ".pak",
}


def _should_skip(path: Path) -> bool:
    """Check if a file should be skipped (binary, hidden, vendored, etc.)."""
    name = path.name.lower()

    # Skip hidden files and directories
    parts = path.parts
    for part in parts:
        if part.startswith(".") and part not in {".github", ".gitlab-ci.yml"}:
            return True

    # Skip common generated / vendored directories
    skip_dirs = {
        "node_modules", "vendor", "venv", ".venv", "__pycache__",
        "dist", "build", ".next", ".nuxt", "target", "out",
        ".tox", ".eggs", ".mypy_cache", ".pytest_cache",
        "coverage", ".coverage", ".nyc_output",
        "third_party", "third-party", ".git", ".svn", ".hg",
    }
    for part in parts:
        if part.lower() in skip_dirs:
            return True

    # Skip binary extensions
    if path.suffix.lower() in BINARY_EXTENSIONS:
        return True

    # Skip lock files
    if name in {"package-lock.json", "yarn.lock", "pnpm-lock.yaml", "Cargo.lock", "poetry.lock", "Pipfile.lock", "Gemfile.lock", "composer.lock"}:
        return True

    return False


def _count_lines(file_path: Path) -> int:
    """Count non-empty lines in a file."""
    try:
        count = 0
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                if line.strip():
                    count += 1
        return count
    except (OSError, PermissionError):
        return 0


class LanguageAnalyzer:
    """Analyze programming languages used in a repository."""

    def analyze(self, repo_path: Path) -> dict:
        lang_stats = defaultdict(lambda: {"files": 0, "lines": 0})
        total_files = 0
        total_lines = 0

        # Special handling for Dockerfile (no extension)
        for item in repo_path.rglob("*"):
            if not item.is_file():
                continue
            if _should_skip(item):
                continue

            # Check for Dockerfile by name
            if item.name.lower() == "dockerfile" or item.name.lower().startswith("dockerfile."):
                lang_name = "Dockerfile"
            elif item.name.lower() == "makefile" or item.name.lower() == "gnumakefile":
                lang_name = "Makefile"
            elif item.suffix.lower() in LANGUAGE_MAP:
                lang_name = LANGUAGE_MAP[item.suffix.lower()]
            else:
                continue

            lines = _count_lines(item)
            lang_stats[lang_name]["files"] += 1
            lang_stats[lang_name]["lines"] += lines
            total_files += 1
            total_lines += lines

        # Build sorted language list
        languages = []
        for name, stats in sorted(lang_stats.items(), key=lambda x: x[1]["lines"], reverse=True):
            pct = (stats["lines"] / total_lines * 100) if total_lines > 0 else 0
            languages.append({
                "name": name,
                "files": stats["files"],
                "lines": stats["lines"],
                "percentage": round(pct, 1),
            })

        return {
            "languages": languages,
            "total_files": total_files,
            "total_lines": total_lines,
        }
