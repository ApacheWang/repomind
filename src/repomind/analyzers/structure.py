"""
Project structure and architecture analysis.
"""
from pathlib import Path
from typing import List, Dict


# Patterns to detect common project types
PROJECT_INDICATORS = {
    "backend_framework": {
        "FastAPI": ["fastapi"],
        "Django": ["django"],
        "Flask": ["flask"],
        "Express": ["express"],
        "Spring Boot": ["spring-boot"],
        "Rails": ["rails"],
        "Gin": ["gin-gonic"],
        "Actix": ["actix-web"],
        "Starlette": ["starlette"],
        "Fiber": ["fiber"],
        "Koa": ["koa"],
        "NestJS": ["@nestjs/core"],
    },
    "frontend_framework": {
        "React": ["react"],
        "Vue": ["vue"],
        "Angular": ["@angular/core"],
        "Svelte": ["svelte"],
        "Next.js": ["next"],
        "Nuxt": ["nuxt"],
        "Gatsby": ["gatsby"],
        "Remix": ["@remix-run"],
        "Solid": ["solid-js"],
        "Astro": ["astro"],
    },
    "database": {
        "PostgreSQL": ["psycopg2", "pg", "postgres"],
        "MySQL": ["mysql", "pymysql"],
        "MongoDB": ["pymongo", "mongoose", "mongodb"],
        "Redis": ["redis"],
        "SQLite": ["sqlite3", "better-sqlite3"],
        "Prisma": ["prisma"],
        "SQLAlchemy": ["sqlalchemy"],
    },
    "devops": {
        "Docker": ["Dockerfile", "docker-compose.yml", "docker-compose.yaml"],
        "Kubernetes": ["kubernetes", "k8s"],
        "GitHub Actions": [".github/workflows"],
        "CI/CD": [".gitlab-ci.yml", "Jenkinsfile", ".circleci"],
        "Terraform": ["terraform"],
    },
    "testing": {
        "pytest": ["pytest"],
        "Jest": ["jest"],
        "Vitest": ["vitest"],
        "Mocha": ["mocha"],
        "unittest": ["unittest"],
        "JUnit": ["junit"],
        "Cypress": ["cypress"],
        "Playwright": ["playwright"],
    },
    "ai_ml": {
        "PyTorch": ["torch", "pytorch"],
        "TensorFlow": ["tensorflow"],
        "scikit-learn": ["scikit-learn", "sklearn"],
        "LangChain": ["langchain"],
        "OpenAI": ["openai"],
        "Hugging Face": ["transformers", "huggingface"],
        "Anthropic": ["anthropic"],
    },
}

ARCHITECTURE_PATTERNS = {
    "monorepo": ["packages/", "libs/", "apps/", "turbo.json", "nx.json", "lerna.json", "pnpm-workspace.yaml"],
    "microservices": ["docker-compose.yml", "services/", "api-gateway"],
    "mvc": ["models/", "views/", "controllers/", "templates/"],
    "clean_architecture": ["domain/", "use_cases/", "infrastructure/", "presentation/"],
    "feature_based": ["features/", "modules/"],
    "serverless": ["serverless.yml", "samconfig.toml", "template.yaml"],
}


def _detect_from_requirements(repo_path: Path) -> List[str]:
    """Detect dependencies from various config files."""
    deps = []
    checks = {
        "requirements.txt": None,
        "pyproject.toml": None,
        "setup.py": None,
        "setup.cfg": None,
        "package.json": None,
        "Cargo.toml": None,
        "go.mod": None,
        "pom.xml": None,
        "build.gradle": None,
        "Gemfile": None,
        "mix.exs": None,
        "pubspec.yaml": None,
    }
    for filename in checks:
        filepath = repo_path / filename
        if filepath.exists():
            try:
                content = filepath.read_text(encoding="utf-8", errors="ignore").lower()
                deps.append(filename)
            except (OSError, PermissionError):
                pass
    return deps


class StructureAnalyzer:
    """Analyze project structure and detect patterns."""

    def analyze(self, repo_path: Path) -> dict:
        tech_stack = []
        patterns = []
        config_files = _detect_from_requirements(repo_path)

        # Detect tech stack from dependency files
        for config_file in config_files:
            filepath = repo_path / config_file
            try:
                content = filepath.read_text(encoding="utf-8", errors="ignore").lower()
            except (OSError, PermissionError):
                continue

            for category, frameworks in PROJECT_INDICATORS.items():
                for fw_name, indicators in frameworks.items():
                    for indicator in indicators:
                        if indicator.lower() in content:
                            if fw_name not in tech_stack:
                                tech_stack.append(fw_name)
                            break

        # Detect architecture patterns
        for pattern, indicators in ARCHITECTURE_PATTERNS.items():
            for indicator in indicators:
                check_path = repo_path / indicator
                if check_path.exists():
                    patterns.append(pattern)
                    break
            # Also check for directories at any level
            if pattern not in patterns:
                for indicator in indicators:
                    if indicator.endswith("/"):
                        dir_name = indicator.rstrip("/")
                        if any(p.name == dir_name for p in repo_path.rglob("*") if p.is_dir()):
                            patterns.append(pattern)
                            break

        # Detect common files
        has_readme = any(
            (repo_path / f).exists() for f in ["README.md", "README.rst", "README.txt", "README"]
        )
        has_license = any(
            (repo_path / f).exists() for f in ["LICENSE", "LICENSE.md", "LICENSE.txt", "LICENCE"]
        )
        has_gitignore = (repo_path / ".gitignore").exists()
        has_ci = any(
            (repo_path / d).exists() for d in [".github/workflows", ".gitlab-ci.yml", "Jenkinsfile", ".circleci"]
        )

        # Count top-level directories
        top_dirs = [p.name for p in repo_path.iterdir() if p.is_dir() and not p.name.startswith(".")]
        src_dirs = [d for d in top_dirs if d.lower() in {"src", "lib", "pkg", "app", "cmd", "internal"}]

        return {
            "tech_stack": tech_stack,
            "patterns": patterns,
            "config_files": config_files,
            "has_readme": has_readme,
            "has_license": has_license,
            "has_gitignore": has_gitignore,
            "has_ci": has_ci,
            "top_level_dirs": top_dirs,
            "source_dirs": src_dirs,
        }
