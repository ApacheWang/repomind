"""Plugin system for custom analyzers."""
from abc import ABC, abstractmethod
from typing import Dict


class AnalyzerPlugin(ABC):
    """Base class for RepoMind analyzer plugins."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Unique plugin name."""
        ...

    @property
    @abstractmethod
    def description(self) -> str:
        """Short description of what this analyzer does."""
        ...

    @abstractmethod
    def analyze(self, repo_path) -> Dict:
        """
        Run analysis on the repository.

        Args:
            repo_path: Path to the repository root.

        Returns:
            Dictionary with analysis results.
        """
        ...

    def format_result(self, result: Dict) -> str:
        """Optional: Format results for terminal display."""
        return str(result)
