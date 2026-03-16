"""
Dependency analysis — parse package managers and check for issues.
"""
import re
import json
from pathlib import Path
from typing import Dict, List, Optional


def _parse_requirements_txt(filepath: Path) -> Dict:
    """Parse Python requirements.txt or similar."""
    deps = []
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or line.startswith("-"):
                continue
            # Handle various formats: pkg, pkg==1.0, pkg>=1.0, pkg~=1.0
            match = re.match(r'^([A-Za-z0-9_.\-]+)\s*[=<>~!]+\s*([0-9][0-9A-Za-z.*\-]*)', line)
            if match:
                deps.append({"name": match.group(1), "version": match.group(2)})
            elif re.match(r'^[A-Za-z0-9_.\-]+$', line):
                deps.append({"name": line, "version": None})
    return deps


def _parse_package_json(filepath: Path) -> Dict:
    """Parse Node.js package.json."""
    try:
        data = json.loads(filepath.read_text(encoding="utf-8"))
        deps = []
        for dep_type in ["dependencies", "devDependencies", "peerDependencies"]:
            for name, version in data.get(dep_type, {}).items():
                clean_version = re.sub(r'[^0-9.]', '', version)
                deps.append({
                    "name": name,
                    "version": clean_version or None,
                    "type": dep_type,
                })
        return deps
    except (json.JSONDecodeError, OSError):
        return []


def _parse_toml(filepath: Path) -> Dict:
    """Parse pyproject.toml or Cargo.toml for dependencies."""
    deps = []
    try:
        content = filepath.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return deps

    # Simple TOML parsing for dependencies section
    in_deps = False
    for line in content.splitlines():
        stripped = line.strip()
        if stripped.startswith("[dependencies]") or stripped.startswith("[tool.poetry.dependencies]"):
            in_deps = True
            continue
        if stripped.startswith("[") and in_deps:
            in_deps = False
            continue
        if in_deps:
            match = re.match(r'^([A-Za-z0-9_.\-]+)\s*=\s*["\']([^"\']+)["\']', stripped)
            if match:
                clean_version = re.sub(r'[^0-9.]', '', match.group(2))
                deps.append({"name": match.group(1), "version": clean_version or None})
    return deps


def _parse_go_mod(filepath: Path) -> Dict:
    """Parse go.mod."""
    deps = []
    try:
        content = filepath.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return deps

    in_require = False
    for line in content.splitlines():
        stripped = line.strip()
        if stripped == "require (":
            in_require = True
            continue
        if stripped == ")" and in_require:
            in_require = False
            continue
        if in_require or stripped.startswith("require "):
            parts = stripped.replace("require ", "").split()
            if len(parts) >= 2:
                deps.append({"name": parts[0], "version": parts[1].lstrip("v")})
    return deps


def _parse_cargo_toml(filepath: Path) -> Dict:
    """Parse Cargo.toml."""
    deps = []
    try:
        content = filepath.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return deps

    in_deps = False
    for line in content.splitlines():
        stripped = line.strip()
        if stripped.startswith("[dependencies]"):
            in_deps = True
            continue
        if stripped.startswith("[") and in_deps:
            in_deps = False
            continue
        if in_deps:
            match = re.match(r'^([A-Za-z0-9_.\-]+)\s*=\s*["\']([^"\']+)["\']', stripped)
            if match:
                clean_version = re.sub(r'[^0-9.]', '', match.group(2))
                deps.append({"name": match.group(1), "version": clean_version or None})
    return deps


class DependencyAnalyzer:
    """Analyze project dependencies."""

    def analyze(self, repo_path: Path) -> dict:
        all_deps = []
        dep_files = []

        # Python
        for f in ["requirements.txt", "requirements-dev.txt", "requirements/prod.txt"]:
            if (repo_path / f).exists():
                deps = _parse_requirements_txt(repo_path / f)
                all_deps.extend(deps)
                dep_files.append(f)

        if (repo_path / "pyproject.toml").exists():
            deps = _parse_toml(repo_path / "pyproject.toml")
            all_deps.extend(deps)
            dep_files.append("pyproject.toml")

        # Node.js
        if (repo_path / "package.json").exists():
            deps = _parse_package_json(repo_path / "package.json")
            all_deps.extend(deps)
            dep_files.append("package.json")

        # Go
        if (repo_path / "go.mod").exists():
            deps = _parse_go_mod(repo_path / "go.mod")
            all_deps.extend(deps)
            dep_files.append("go.mod")

        # Rust
        if (repo_path / "Cargo.toml").exists() and "pyproject.toml" not in dep_files:
            deps = _parse_cargo_toml(repo_path / "Cargo.toml")
            all_deps.extend(deps)
            dep_files.append("Cargo.toml")

        # Deduplicate by name
        seen = set()
        unique_deps = []
        for dep in all_deps:
            if dep["name"].lower() not in seen:
                seen.add(dep["name"].lower())
                unique_deps.append(dep)

        # Detect common issues
        outdated = []
        vulnerable = []
        known_outdated = {
            "pyyaml": "6.0.2", "django": "5.0", "flask": "3.0",
            "requests": "2.31", "numpy": "1.26", "pillow": "10.2",
            "lodash": "4.17.21", "express": "4.18", "react": "18.2",
            "webpack": "5.90", "eslint": "8.56",
        }
        known_vulnerable = {
            "pyyaml": "CVE-2020-14343",
            "log4j": "CVE-2021-44228",
            "lodash": "CVE-2021-23337",
            "minimist": "CVE-2020-7598",
            "node-forge": "CVE-2022-0122",
        }

        for dep in unique_deps:
            name_lower = dep["name"].lower()
            if name_lower in known_outdated:
                outdated.append({
                    "name": dep["name"],
                    "current": dep.get("version", "unknown"),
                    "latest": known_outdated[name_lower],
                })
            if name_lower in known_vulnerable:
                vulnerable.append({
                    "name": dep["name"],
                    "version": dep.get("version", "unknown"),
                    "advisory": known_vulnerable[name_lower],
                    "severity": "high" if name_lower in {"log4j", "node-forge"} else "medium",
                })

        return {
            "dependencies": unique_deps,
            "total": len(unique_deps),
            "dep_files": dep_files,
            "outdated": len(outdated),
            "outdated_packages": outdated,
            "vulnerable": len(vulnerable),
            "vulnerabilities": vulnerable,
        }
