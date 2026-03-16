"""
RepoMind CLI — AI-Powered Repository Intelligence
"""
import os
import sys
import json
import time
from pathlib import Path
from typing import Optional

# Force UTF-8 on Windows
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.text import Text

from . import __version__
from .analyzers.languages import LanguageAnalyzer
from .analyzers.structure import StructureAnalyzer
from .analyzers.security import SecurityAnalyzer
from .analyzers.dependencies import DependencyAnalyzer
from .analyzers.health import HealthAnalyzer
from .formatters.markdown import MarkdownFormatter
from .formatters.json_formatter import JsonFormatter

console = Console(force_terminal=True)


def print_banner():
    banner = Text()
    banner.append("\n  ╔══════════════════════════════════════════════════════╗\n", style="bold cyan")
    banner.append("  ║", style="bold cyan")
    banner.append("                  🧠 RepoMind v", style="bold white")
    banner.append(__version__, style="bold yellow")
    banner.append("                  ", style="bold white")
    banner.append("║\n", style="bold cyan")
    banner.append("  ║", style="bold cyan")
    banner.append("         AI-Powered Repository Intelligence          ", style="bold white")
    banner.append("║\n", style="bold cyan")
    banner.append("  ╚══════════════════════════════════════════════════════╝\n", style="bold cyan")
    console.print(banner)


def resolve_path(path: str) -> Path:
    """Resolve repository path, cloning if it's a URL."""
    p = Path(path).resolve()
    if not p.exists():
        console.print(f"❌ Path does not exist: {p}", style="red")
        sys.exit(1)
    if not (p / ".git").exists():
        console.print(f"⚠️  Warning: No .git directory found in {p}. Some features may be limited.", style="yellow")
    return p


@click.group()
@click.version_option(__version__, prog_name="repomind")
def cli():
    """🧠 RepoMind — AI-Powered Repository Intelligence"""
    pass


@cli.command()
@click.argument("path", default=".")
def analyze(path: str):
    """Analyze a repository and display results in terminal."""
    print_banner()
    repo_path = resolve_path(path)
    console.print(f"\n📁 Analyzing: [bold cyan]{repo_path.name}[/bold cyan]\n")

    start_time = time.time()

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
        transient=True,
    ) as progress:
        # Language analysis
        progress.add_task("Detecting languages...", total=None)
        lang_analyzer = LanguageAnalyzer()
        lang_result = lang_analyzer.analyze(repo_path)

        # Structure analysis
        progress.add_task("Analyzing structure...", total=None)
        struct_analyzer = StructureAnalyzer()
        struct_result = struct_analyzer.analyze(repo_path)

        # Dependency analysis
        progress.add_task("Auditing dependencies...", total=None)
        dep_analyzer = DependencyAnalyzer()
        dep_result = dep_analyzer.analyze(repo_path)

        # Security analysis
        progress.add_task("Scanning for security issues...", total=None)
        sec_analyzer = SecurityAnalyzer()
        sec_result = sec_analyzer.analyze(repo_path)

        # Health analysis
        progress.add_task("Calculating health score...", total=None)
        health_analyzer = HealthAnalyzer()
        health_result = health_analyzer.analyze(
            repo_path, lang_result, struct_result, dep_result, sec_result
        )

    elapsed = time.time() - start_time

    # Display results
    _display_overview(repo_path, lang_result, dep_result)
    _display_health(health_result)
    _display_security(sec_result)
    _display_languages(lang_result)
    _display_structure(struct_result)

    console.print(f"\n⏱️  Analysis completed in [bold green]{elapsed:.1f}s[/bold green]\n")


@cli.command()
@click.argument("path", default=".")
@click.option("--format", "fmt", type=click.Choice(["markdown", "json"]), default="markdown", help="Output format")
@click.option("--output", "-o", type=click.Path(), help="Output file path")
def report(path: str, fmt: str, output: Optional[str]):
    """Generate a full analysis report."""
    repo_path = resolve_path(path)

    with console.status("[bold cyan]Analyzing repository..."):
        lang_analyzer = LanguageAnalyzer()
        struct_analyzer = StructureAnalyzer()
        dep_analyzer = DependencyAnalyzer()
        sec_analyzer = SecurityAnalyzer()
        health_analyzer = HealthAnalyzer()

        lang_result = lang_analyzer.analyze(repo_path)
        struct_result = struct_analyzer.analyze(repo_path)
        dep_result = dep_analyzer.analyze(repo_path)
        sec_result = sec_analyzer.analyze(repo_path)
        health_result = health_analyzer.analyze(
            repo_path, lang_result, struct_result, dep_result, sec_result
        )

    all_results = {
        "repo": str(repo_path),
        "languages": lang_result,
        "structure": struct_result,
        "dependencies": dep_result,
        "security": sec_result,
        "health": health_result,
    }

    if fmt == "markdown":
        formatter = MarkdownFormatter()
        content = formatter.format(all_results)
    else:
        formatter = JsonFormatter()
        content = formatter.format(all_results)

    if output:
        Path(output).write_text(content, encoding="utf-8")
        console.print(f"✅ Report saved to [bold green]{output}[/bold green]")
    else:
        console.print(content)


@cli.command()
@click.argument("path", default=".")
@click.option("--severity", type=click.Choice(["low", "medium", "high", "critical"]), default="low", help="Minimum severity level")
@click.option("--include-deps", is_flag=True, help="Include dependency vulnerabilities")
def audit(path: str, severity: str, include_deps: bool):
    """Run a security audit on the repository."""
    print_banner()
    repo_path = resolve_path(path)
    console.print(f"\n🔍 Auditing: [bold cyan]{repo_path.name}[/bold cyan]\n")

    sec_analyzer = SecurityAnalyzer()
    sec_result = sec_analyzer.analyze(repo_path)

    severity_order = {"low": 0, "medium": 1, "high": 2, "critical": 3}
    min_severity = severity_order[severity]

    issues = [i for i in sec_result.get("issues", [])
              if severity_order.get(i.get("severity", "low"), 0) >= min_severity]

    if include_deps:
        dep_analyzer = DependencyAnalyzer()
        dep_result = dep_analyzer.analyze(repo_path)
        for vuln in dep_result.get("vulnerabilities", []):
            issues.append({
                "type": "dependency",
                "severity": vuln.get("severity", "medium"),
                "file": vuln.get("file", "package.json"),
                "line": None,
                "description": f"Vulnerable dependency: {vuln.get('name', 'unknown')} {vuln.get('version', '')} — {vuln.get('advisory', '')}",
            })

    if not issues:
        console.print("✅ [bold green]No issues found![/bold green]\n")
        return

    _display_security({"issues": issues})

    # Summary
    severity_counts = {}
    for issue in issues:
        s = issue.get("severity", "low")
        severity_counts[s] = severity_counts.get(s, 0) + 1

    console.print(f"\n📊 Summary: ", end="")
    for s, count in sorted(severity_counts.items(), key=lambda x: severity_order.get(x[0], 0), reverse=True):
        color = {"critical": "bold red", "high": "red", "medium": "yellow", "low": "green"}.get(s, "white")
        console.print(f"[{color}]{count} {s.upper()}[/{color}]  ", end="")
    console.print()


def _display_overview(repo_path, lang_result, dep_result):
    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column()
    table.add_column(style="bold white")

    total_files = lang_result.get("total_files", 0)
    total_lines = lang_result.get("total_lines", 0)
    deps = dep_result.get("total", 0)
    outdated = dep_result.get("outdated", 0)
    vulnerable = dep_result.get("vulnerable", 0)

    table.add_row("  ├─", f"📝 Files: {total_files:,}")
    table.add_row("  ├─", f"📝 Lines of Code: {total_lines:,}")
    table.add_row("  ├─", f"📦 Dependencies: {deps} ({outdated} ⚠️ outdated, {vulnerable} 🔴 vulnerable)")
    console.print(table)


def _display_health(health_result):
    score = health_result.get("score", 0)
    color = "bold green" if score >= 80 else "bold yellow" if score >= 60 else "bold red"

    panel_content = Text()
    for metric, value in health_result.get("metrics", {}).items():
        status_emoji = "✅" if value.get("status") == "good" else "⚠️" if value.get("status") == "warning" else "❌"
        panel_content.append(f"  {status_emoji} {metric}: {value.get('value', 'N/A')}\n")

    console.print(Panel(panel_content, title=f"🏥 Health Score: [{color}]{score}/100[/{color}]", border_style="cyan"))


def _display_security(sec_result):
    issues = sec_result.get("issues", [])
    if not issues:
        console.print("\n🛡️ [bold green]No security issues detected![/bold green]\n")
        return

    table = Table(title="🚨 Security Issues", show_lines=True)
    table.add_column("Severity", style="bold", width=10)
    table.add_column("File", style="cyan", max_width=40)
    table.add_column("Line", style="dim", width=6)
    table.add_column("Description", style="white")

    severity_colors = {"critical": "bold red", "high": "red", "medium": "yellow", "low": "green"}

    for issue in issues[:20]:  # Limit display
        sev = issue.get("severity", "low")
        table.add_row(
            f"[{severity_colors.get(sev, 'white')}]{sev.upper()}[/{severity_colors.get(sev, 'white')}]",
            issue.get("file", "unknown"),
            str(issue.get("line", "-")),
            issue.get("description", ""),
        )

    if len(issues) > 20:
        table.add_row("...", f"[dim]+{len(issues) - 20} more issues[/dim]", "", "")

    console.print(table)


def _display_languages(lang_result):
    languages = lang_result.get("languages", [])
    if not languages:
        return

    console.print()
    table = Table(title="🗂️ Languages", show_header=True)
    table.add_column("Language", style="bold cyan")
    table.add_column("Files", justify="right", style="white")
    table.add_column("Lines", justify="right", style="white")
    table.add_column("%", justify="right", style="bold white")
    table.add_column("", justify="left")

    total_lines = lang_result.get("total_lines", 1)
    for lang in languages[:10]:
        pct = lang.get("percentage", 0)
        bar_len = int(pct / 5)
        bar = "█" * bar_len + "░" * (20 - bar_len)
        table.add_row(
            lang.get("name", "Unknown"),
            f"{lang.get('files', 0):,}",
            f"{lang.get('lines', 0):,}",
            f"{pct:.1f}%",
            f"[cyan]{bar}[/cyan]",
        )

    console.print(table)


def _display_structure(struct_result):
    patterns = struct_result.get("patterns", [])
    tech_stack = struct_result.get("tech_stack", [])
    if not patterns and not tech_stack:
        return

    console.print()
    table = Table(title="🏗️ Architecture", show_header=False, box=None)
    table.add_column(style="bold")
    table.add_column(style="white")

    if tech_stack:
        table.add_row("  🔧 Tech Stack", ", ".join(tech_stack))
    for pattern in patterns:
        table.add_row(f"  📐 Pattern", pattern)

    console.print(table)


def main():
    cli()


if __name__ == "__main__":
    main()
