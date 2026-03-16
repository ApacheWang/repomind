"""JSON report formatter."""
import json
from typing import Dict, Any


class JsonFormatter:
    """Format analysis results as JSON."""

    def format(self, results: Dict[str, Any]) -> str:
        return json.dumps(results, indent=2, ensure_ascii=False, default=str)
