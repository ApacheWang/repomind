"""
Health score calculation based on all analyzer results.
"""
from pathlib import Path
from typing import Dict, Any


class HealthAnalyzer:
    """Calculate an overall health score for the repository."""

    def analyze(self, repo_path: Path, lang_result: Dict, struct_result: Dict,
                dep_result: Dict, sec_result: Dict) -> dict:
        score = 100
        metrics = {}

        # 1. Security impact (-0 to -30)
        sec_issues = sec_result.get("total", 0)
        sec_critical = sec_result.get("critical", 0)
        sec_high = sec_result.get("high", 0)
        sec_penalty = min(30, sec_critical * 10 + sec_high * 5 + sec_issues)
        score -= sec_penalty
        sec_status = "good" if sec_issues == 0 else "warning" if sec_critical == 0 else "critical"
        metrics["Security"] = {
            "value": f"{sec_issues} issue(s) ({sec_critical} critical, {sec_high} high)",
            "status": sec_status,
        }

        # 2. Dependency health (-0 to -20)
        total_deps = dep_result.get("total", 0)
        outdated = dep_result.get("outdated", 0)
        vulnerable = dep_result.get("vulnerable", 0)
        dep_penalty = min(20, outdated * 2 + vulnerable * 8)
        score -= dep_penalty
        dep_status = "good" if outdated == 0 and vulnerable == 0 else "warning" if vulnerable == 0 else "critical"
        metrics["Dependencies"] = {
            "value": f"{total_deps} total ({outdated} outdated, {vulnerable} vulnerable)",
            "status": dep_status,
        }

        # 3. Documentation (-0 to -15)
        has_readme = struct_result.get("has_readme", False)
        has_license = struct_result.get("has_license", False)
        has_ci = struct_result.get("has_ci", False)
        doc_score = sum([has_readme, has_license, has_ci])
        doc_penalty = (3 - doc_score) * 5
        score -= doc_penalty
        doc_items = []
        if has_readme:
            doc_items.append("README ✅")
        if has_license:
            doc_items.append("LICENSE ✅")
        if has_ci:
            doc_items.append("CI/CD ✅")
        if not has_readme:
            doc_items.append("README ❌")
        if not has_license:
            doc_items.append("LICENSE ❌")
        if not has_ci:
            doc_items.append("CI/CD ❌")
        doc_status = "good" if doc_score >= 3 else "warning" if doc_score >= 2 else "critical"
        metrics["Documentation"] = {
            "value": ", ".join(doc_items),
            "status": doc_status,
        }

        # 4. Project maturity (-0 to -15)
        has_src = bool(struct_result.get("source_dirs", []))
        has_tests = any("test" in d.lower() for d in struct_result.get("top_level_dirs", []))
        has_config = bool(struct_result.get("config_files", []))
        maturity_score = sum([has_src, has_tests, has_config])
        maturity_penalty = (3 - maturity_score) * 5
        score -= maturity_penalty
        maturity_items = []
        if has_src:
            maturity_items.append("Source structure ✅")
        if has_tests:
            maturity_items.append("Tests ✅")
        else:
            maturity_items.append("Tests ❌")
        if has_config:
            maturity_items.append("Package config ✅")
        maturity_status = "good" if maturity_score >= 3 else "warning" if maturity_score >= 2 else "critical"
        metrics["Maturity"] = {
            "value": ", ".join(maturity_items),
            "status": maturity_status,
        }

        # 5. Code size balance (-0 to -10)
        languages = lang_result.get("languages", [])
        if languages:
            top_lang_pct = languages[0].get("percentage", 0)
            if top_lang_pct > 90:
                size_penalty = 10
                size_status = "warning"
                size_value = f"Very concentrated ({top_lang_pct:.0f}% {languages[0]['name']})"
            elif top_lang_pct > 70:
                size_penalty = 5
                size_status = "good"
                size_value = f"Primary: {languages[0]['name']} ({top_lang_pct:.0f}%)"
            else:
                size_penalty = 0
                size_status = "good"
                size_value = f"Well-balanced ({len(languages)} languages)"
        else:
            size_penalty = 10
            size_status = "critical"
            size_value = "No source files detected"
        score -= size_penalty
        metrics["Code Balance"] = {
            "value": size_value,
            "status": size_status,
        }

        # 6. Tech stack diversity (-0 to -10)
        tech_stack = struct_result.get("tech_stack", [])
        if len(tech_stack) >= 4:
            stack_penalty = 0
            stack_status = "good"
        elif len(tech_stack) >= 2:
            stack_penalty = 3
            stack_status = "good"
        elif len(tech_stack) == 1:
            stack_penalty = 5
            stack_status = "warning"
        else:
            stack_penalty = 10
            stack_status = "warning"
        score -= stack_penalty
        metrics["Tech Stack"] = {
            "value": f"{len(tech_stack)} framework(s) detected: {', '.join(tech_stack) if tech_stack else 'None detected'}",
            "status": stack_status,
        }

        # Clamp score
        score = max(0, min(100, score))

        return {
            "score": score,
            "grade": self._score_to_grade(score),
            "metrics": metrics,
        }

    @staticmethod
    def _score_to_grade(score: int) -> str:
        if score >= 90:
            return "A+"
        elif score >= 80:
            return "A"
        elif score >= 70:
            return "B"
        elif score >= 60:
            return "C"
        elif score >= 50:
            return "D"
        else:
            return "F"
