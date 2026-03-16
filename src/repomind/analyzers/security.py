"""
Security analysis — detect secrets, vulnerabilities, and anti-patterns.
"""
import re
from pathlib import Path
from typing import List, Dict


# Regex patterns for common secret types
SECRET_PATTERNS = {
    "AWS Access Key": {
        "regex": r'(?:AKIA|ABIA|ACCA|ASIA)[0-9A-Z]{16}',
        "severity": "critical",
        "description": "AWS access key detected",
    },
    "AWS Secret Key": {
        "regex": r'(?i)aws_secret_access_key\s*[=:]\s*["\']?[A-Za-z0-9/+=]{40}["\']?',
        "severity": "critical",
        "description": "AWS secret access key detected",
    },
    "GitHub Token": {
        "regex": r'(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9_]{36,}',
        "severity": "critical",
        "description": "GitHub personal access token detected",
    },
    "Slack Token": {
        "regex": r'xox[baprs]-[A-Za-z0-9-]{10,}',
        "severity": "high",
        "description": "Slack token detected",
    },
    "Google API Key": {
        "regex": r'AIza[0-9A-Za-z\-_]{35}',
        "severity": "high",
        "description": "Google API key detected",
    },
    "Generic API Key": {
        "regex": r'(?i)(?:api[_-]?key|api[_-]?secret|auth[_-]?token|access[_-]?token|private[_-]?key|secret[_-]?key)\s*[=:]\s*["\']?[A-Za-z0-9\-_]{20,}["\']?',
        "severity": "high",
        "description": "Potential API key or secret detected",
    },
    "Private Key": {
        "regex": r'-----BEGIN (?:RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----',
        "severity": "critical",
        "description": "Private key file detected",
    },
    "Database Connection String": {
        "regex": r'(?i)(?:mongodb|mysql|postgres|redis)://[^\s"\']+:[^\s"\']+@[^\s"\']+',
        "severity": "high",
        "description": "Database connection string with credentials detected",
    },
    "JWT Secret": {
        "regex": r'(?i)jwt[_-]?secret\s*[=:]\s*["\'][^"\']{8,}["\']',
        "severity": "high",
        "description": "JWT secret hardcoded",
    },
    "Password in Code": {
        "regex": r'(?i)password\s*[=:]\s*["\'][^"\']{4,}["\']',
        "severity": "medium",
        "description": "Hardcoded password detected",
    },
}

# Security anti-patterns
SECURITY_ANTI_PATTERNS = {
    "SQL Injection Risk": {
        "regex": r'(?:execute|cursor\.execute|query)\s*\(\s*(?:["\'].*%[sd]|f["\'].*\{)',
        "severity": "high",
        "description": "Potential SQL injection via string formatting",
        "file_extensions": [".py", ".js", ".ts", ".java", ".go", ".rb", ".php"],
    },
    "eval() Usage": {
        "regex": r'\beval\s*\(',
        "severity": "medium",
        "description": "Use of eval() can lead to code injection",
        "file_extensions": [".py", ".js", ".ts", ".php", ".rb"],
    },
    "pickle.loads": {
        "regex": r'pickle\.loads',
        "severity": "high",
        "description": "pickle.loads() on untrusted data can lead to RCE",
        "file_extensions": [".py"],
    },
    "subprocess shell=True": {
        "regex": r'subprocess\.(?:call|run|Popen)\([^)]*shell\s*=\s*True',
        "severity": "high",
        "description": "subprocess with shell=True can lead to command injection",
        "file_extensions": [".py"],
    },
    "assert in Production": {
        "regex": r'\bassert\s+',
        "severity": "low",
        "description": "assert statements are removed with -O flag, don't use for security checks",
        "file_extensions": [".py"],
    },
    "Debug Mode Enabled": {
        "regex": r'(?i)(?:debug\s*=\s*True|DEBUG\s*=\s*[Tt]rue|app\.debug\s*=\s*True)',
        "severity": "medium",
        "description": "Debug mode appears to be enabled in code",
        "file_extensions": [".py", ".js", ".ts", ".rb", ".php", ".yaml", ".yml", ".json"],
    },
}

# Files/directories that should never be in a repo
FORBIDDEN_PATTERNS = {
    ".env": {"severity": "high", "description": ".env file detected — may contain secrets"},
    "id_rsa": {"severity": "critical", "description": "SSH private key detected"},
    "id_dsa": {"severity": "critical", "description": "SSH private key detected"},
    ".htpasswd": {"severity": "high", "description": "Apache password file detected"},
    "credentials.json": {"severity": "high", "description": "Credentials file detected"},
    "secret_key.rb": {"severity": "high", "description": "Secret key file detected"},
}

SKIP_DIRS = {
    "node_modules", ".git", ".svn", ".hg", "vendor", "venv", ".venv",
    "__pycache__", "dist", "build", ".next", ".nuxt", "target", "out",
    ".tox", ".eggs", ".mypy_cache", ".pytest_cache", "coverage",
}


class SecurityAnalyzer:
    """Scan repository for security issues."""

    def analyze(self, repo_path: Path) -> dict:
        issues = []

        # Check for forbidden files
        for item in repo_path.rglob("*"):
            if not item.is_file():
                continue
            rel = str(item.relative_to(repo_path)).replace("\\", "/")
            for pattern, info in FORBIDDEN_PATTERNS.items():
                # Check filename match
                if item.name == pattern or rel == pattern:
                    issues.append({
                        "type": "forbidden_file",
                        "severity": info["severity"],
                        "file": rel,
                        "line": None,
                        "description": info["description"],
                    })
                    break
                # Check for .env variants
                if pattern == ".env" and (item.name.startswith(".env") or item.name.endswith(".env")):
                    if item.name not in {".env.example", ".env.template", ".env.sample"}:
                        issues.append({
                            "type": "forbidden_file",
                            "severity": info["severity"],
                            "file": rel,
                            "line": None,
                            "description": info["description"],
                        })
                        break

        # Scan source files for secrets and anti-patterns
        all_patterns = {**SECRET_PATTERNS, **SECURITY_ANTI_PATTERNS}
        for item in repo_path.rglob("*"):
            if not item.is_file():
                continue
            if any(part in SKIP_DIRS for part in item.parts):
                continue
            if item.suffix in {".png", ".jpg", ".gif", ".pdf", ".zip", ".exe", ".dll", ".so"}:
                continue

            rel = str(item.relative_to(repo_path)).replace("\\", "/")

            for pattern_name, pattern_info in all_patterns.items():
                # Skip if file extension doesn't match
                allowed_exts = pattern_info.get("file_extensions")
                if allowed_exts and item.suffix.lower() not in allowed_exts:
                    continue

                try:
                    content = item.read_text(encoding="utf-8", errors="ignore")
                except (OSError, PermissionError):
                    continue

                for i, line in enumerate(content.splitlines(), 1):
                    if re.search(pattern_info["regex"], line):
                        # Skip comments
                        stripped = line.strip()
                        if stripped.startswith(("#", "//", "/*", "*", "'''", '"""', "<!--", "--")):
                            # But don't skip secrets even in comments
                            if pattern_info["severity"] not in ("critical", "high"):
                                continue
                            if "key" not in pattern_name.lower() and "secret" not in pattern_name.lower() and "token" not in pattern_name.lower() and "password" not in pattern_name.lower():
                                continue

                        issues.append({
                            "type": pattern_info.get("type", "pattern_match"),
                            "severity": pattern_info["severity"],
                            "file": rel,
                            "line": i,
                            "description": f"[{pattern_name}] {pattern_info['description']}",
                        })

        # Deduplicate (same file + same line)
        seen = set()
        unique_issues = []
        for issue in issues:
            key = (issue["file"], issue["line"], issue["description"][:50])
            if key not in seen:
                seen.add(key)
                unique_issues.append(issue)

        # Sort by severity
        severity_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
        unique_issues.sort(key=lambda x: severity_order.get(x["severity"], 4))

        return {
            "issues": unique_issues,
            "total": len(unique_issues),
            "critical": sum(1 for i in unique_issues if i["severity"] == "critical"),
            "high": sum(1 for i in unique_issues if i["severity"] == "high"),
            "medium": sum(1 for i in unique_issues if i["severity"] == "medium"),
            "low": sum(1 for i in unique_issues if i["severity"] == "low"),
        }
