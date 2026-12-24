"""Smart AUTO-ENGINEERING MODE skill router to minimize token usage."""
import re
from functools import lru_cache
from pathlib import Path
from typing import Dict, List

from .assets import installed_asset_roots

ROOT = Path(__file__).resolve().parents[2]

SKILL_RULES: Dict[str, Dict[str, List[str]]] = {
    "project-intelligence-mapping": {
        "keywords": ["map", "understand", "architecture", "trace", "impact", "خريطة", "فهم", "تحليل", "هيكل", "علاقات"],
        "globs": [],
    },
    "project-discovery": {
        "keywords": ["new project", "onboard", "discover", "inventory", "explore repo", "اكتشاف", "استكشاف"],
        "globs": ["README", "package.json", "pyproject.toml"],
    },
    "requirements-engineering": {
        "keywords": ["requirement", "spec", "user story", "acceptance criteria", "feature", "متطلبات", "مواصفات", "ميزة"],
        "globs": [],
    },
    "software-architecture": {
        "keywords": ["architecture", "design pattern", "refactor", "module", "layer", "microservice", "معمارية", "تصميم"],
        "globs": [],
    },
    "database-engineering": {
        "keywords": ["sql", "database", "schema", "migration", "index", "query", "orm", "transaction", "prisma", "postgres", "sqlite", "قاعدة بيانات", "استعلام"],
        "globs": [".sql", "models", "migrations", "schema"],
    },
    "code-quality": {
        "keywords": ["lint", "format", "clean", "duplicate", "smell", "readability", "refactor", "جودة", "تكرار", "تنظيف"],
        "globs": [],
    },
    "api-engineering": {
        "keywords": ["api", "endpoint", "rest", "graphql", "route", "openapi", "swagger", "webhook", "واجهة"],
        "globs": ["routes", "api", "controllers", "views"],
    },
    "dependency-management": {
        "keywords": ["dependency", "package", "upgrade", "lockfile", "npm", "pip", "cve", "library", "تبعية", "مكتبة", "حزمة"],
        "globs": ["package.json", "requirements.txt", "pyproject.toml", "Cargo.toml", "go.mod"],
    },
    "technical-debt-management": {
        "keywords": ["debt", "legacy", "deprecat", "deprecation", "cleanup", "todo", "دين تقني", "قديم"],
        "globs": [],
    },
    "documentation-engineering": {
        "keywords": ["doc", "docs", "readme", "changelog", "guide", "comment", "adr", "توثيق", "دليل"],
        "globs": [".md", "docs/"],
    },
    "release-management": {
        "keywords": ["release", "version", "semver", "tag", "publish", "rollout", "إصدار", "نشر"],
        "globs": ["CHANGELOG"],
    },
    "platform-engineering": {
        "keywords": ["platform", "scaffolding", "developer experience", "dx", "internal tool", "template", "منصة"],
        "globs": [],
    },
    "secure-development": {
        "keywords": ["security", "auth", "authentication", "authorization", "idor", "sqli", "sql injection", "injection", "xss", "csrf", "secret", "password", "token", "jwt", "rbac", "permission", "encrypt", "encryption", "أمان", "ثغرة", "صلاحيات", "تسريب"],
        "globs": ["auth", "security", "middleware", ".env"],
    },
    "testing-engineering": {
        "keywords": ["test", "pytest", "jest", "vitest", "coverage", "unit", "integration", "e2e", "regression", "اختبار", "تغطية"],
        "globs": ["test_", "_test.", ".spec.", "tests/"],
    },
    "debugging-root-cause": {
        "keywords": ["bug", "error", "crash", "fix", "exception", "trace", "debug", "root cause", "خطأ", "عطل", "إصلاح", "سبب جذري"],
        "globs": [],
    },
    "code-review-audit": {
        "keywords": ["review", "audit", "pr", "pull request", "diff", "inspect", "مراجعة", "تدقيق"],
        "globs": [],
    },
    "performance-engineering": {
        "keywords": ["performance", "slow", "latency", "n+1", "memory", "cpu", "cache", "benchmark", "أداء", "بطء", "ذاكرة"],
        "globs": [],
    },
    "observability-engineering": {
        "keywords": ["log", "metric", "trace", "telemetry", "otel", "prometheus", "monitor", "مراقبة", "سجلات"],
        "globs": [],
    },
    "reliability-engineering": {
        "keywords": ["reliability", "slo", "sli", "retry", "timeout", "circuit breaker", "failover", "backup", "موثوقية", "اعتمادية"],
        "globs": [],
    },
    "incident-response": {
        "keywords": ["incident", "outage", "postmortem", "sev1", "rollback", "breach", "حادثة", "انقطاع"],
        "globs": [],
    },
    "privacy-data-protection": {
        "keywords": ["privacy", "pii", "gdpr", "consent", "anonymize", "retention", "خصوصية", "بيانات شخصية"],
        "globs": [],
    },
    "accessibility-engineering": {
        "keywords": ["a11y", "accessibility", "aria", "wcag", "screen reader", "contrast", "إمكانية الوصول"],
        "globs": [".tsx", ".jsx", ".html", ".css"],
    },
    "concurrency-distributed-systems": {
        "keywords": ["race", "concurrency", "deadlock", "lock", "thread", "async", "mutex", "idempotent", "queue", "distributed", "تزامن", "سباق"],
        "globs": [],
    },
    "data-engineering": {
        "keywords": ["etl", "pipeline", "warehouse", "spark", "airflow", "parquet", "data quality", "خط أنابيب", "هندسة بيانات"],
        "globs": [],
    },
    "compliance-governance": {
        "keywords": ["compliance", "soc2", "iso", "hipaa", "pci", "policy", "license", "governance", "امتثال", "حوكمة"],
        "globs": ["LICENSE"],
    },
    "devops-deployment": {
        "keywords": ["docker", "kubernetes", "k8s", "ci", "cd", "github actions", "terraform", "deploy", "helm", "نشر", "حاوية"],
        "globs": ["Dockerfile", ".github/workflows", "docker-compose", ".tf"],
    },
    "cost-optimization": {
        "keywords": ["cost", "billing", "finops", "cloud spend", "token cost", "تكلفة", "ميزانية"],
        "globs": [],
    },
    "ai-agent-governance": {
        "keywords": ["agent", "guardrail", "prompt injection", "tool permission", "hook", "mcp", "compatibility", "opencode", "antigravity", "plugin", "وكيل", "حوكمة وكيل", "توافق"],
        "globs": [".agents/", ".opencode/"],
    },
    "ai-output-evaluation": {
        "keywords": ["eval", "evaluation", "hallucination", "benchmark", "false positive", "accuracy", "تقييم", "هلوسة"],
        "globs": [],
    },
}


def _keyword_matches(keyword: str, prompt_low: str) -> bool:
    """Word-aware ASCII matching (allows simple inflections); substring for Arabic."""
    kw = keyword.lower()
    if not kw.isascii():
        return kw in prompt_low
    pattern = r"(?<![a-z0-9])" + re.escape(kw) + r"(?:s|es|ed|ing|d)?(?![a-z0-9])"
    return re.search(pattern, prompt_low) is not None


@lru_cache(maxsize=1)
def _skill_description_chars() -> Dict[str, int]:
    candidates = [ROOT / ".agents" / "skills"] + [root / ".agents" / "skills" for root in installed_asset_roots()]
    skills_dir = next((path for path in candidates if path.is_dir()), candidates[0])
    sizes: Dict[str, int] = {}
    for skill in SKILL_RULES:
        skill_file = skills_dir / skill / "SKILL.md"
        try:
            text = skill_file.read_text(encoding="utf-8")
        except OSError:
            sizes[skill] = len(skill)
            continue
        desc = next((line for line in text.splitlines() if line.startswith("description:")), "")
        sizes[skill] = len(desc)
    return sizes


def route_skills(prompt: str, changed_files: List[str] = None, max_skills: int = 4) -> Dict[str, object]:
    """Return minimal, ranked list of relevant skills for a task."""
    changed_files = changed_files or []
    prompt_low = prompt.lower()
    scores: Dict[str, int] = {}
    reasons: Dict[str, List[str]] = {}

    for skill, rule in SKILL_RULES.items():
        score = 0
        why: List[str] = []
        for kw in rule["keywords"]:
            if _keyword_matches(kw, prompt_low):
                score += 3 if len(kw) >= 5 else 2
                why.append(f"keyword:{kw}")
        for g in rule["globs"]:
            if any(g.lower() in cf.lower() for cf in changed_files):
                score += 2
                why.append(f"file:{g}")
        if score > 0:
            scores[skill] = score
            reasons[skill] = why[:3]

    # Always classify risk level
    risk_skills = {"secure-development", "database-engineering", "concurrency-distributed-systems", "incident-response"}
    high_risk = any(s in risk_skills for s in scores)

    ranked = sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))[:max_skills]
    selected = [k for k, _ in ranked]

    if not selected:
        selected = ["project-intelligence-mapping", "code-quality"]
        reasons["project-intelligence-mapping"] = ["default:context-first"]
        reasons["code-quality"] = ["default:quality-baseline"]

    sizes = _skill_description_chars()
    total_chars = sum(sizes.values()) or 1
    selected_chars = sum(sizes.get(s, len(s)) for s in selected)
    return {
        "selected_skills": selected,
        "risk_level": "high" if high_risk else "standard",
        "reasons": {s: reasons.get(s, []) for s in selected},
        "total_available_skills": len(SKILL_RULES),
        "token_savings_ratio": round(1.0 - (selected_chars / total_chars), 2),
    }
