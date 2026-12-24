"""Strict verification status taxonomy and structured report models."""
from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import List, Dict, Any


class CheckStatus(str, Enum):
    PASSED = "Passed"
    FAILED = "Failed"
    BLOCKED = "Blocked"
    NEEDS_REVIEW = "Needs Review"
    NOT_APPLICABLE = "Not Applicable"
    NOT_TESTED = "Not Tested"


class Severity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


@dataclass
class Finding:
    rule_id: str
    category: str
    severity: str
    file: str
    line: int
    message: str
    recommendation: str
    confidence: str = "high"
    evidence: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class CheckResult:
    name: str
    tier: str
    status: str
    duration_ms: float
    summary: str
    cached: bool = False
    findings: List[Finding] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d["findings"] = [f.to_dict() if hasattr(f, "to_dict") else f for f in self.findings]
        return d
