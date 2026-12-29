"""Core data models for TestTruth static, diff, and mutation verification."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class TestFinding:
    """Single static or diff-based test verification finding."""

    code: str
    severity: str  # "high" | "medium" | "low" | "suppressed"
    category: str
    file_path: str
    line: int
    test_name: str
    message: str
    suggestion: str = ""
    suppressed_reason: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class MutantOutcome:
    """Execution result for a single controlled AST bug mutation."""

    mutant_id: str
    source_file: str
    line: int
    mutation_kind: str
    original_code: str
    mutated_code: str
    killed: bool
    detail: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class MutationReport:
    """Aggregated mutation verification scorecard showing escaped defects."""

    total_mutants: int
    killed_mutants: int
    survived_mutants: int
    mutation_score_pct: float
    escaped_examples: tuple[MutantOutcome, ...]
    outcomes: tuple[MutantOutcome, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "total_mutants": self.total_mutants,
            "killed_mutants": self.killed_mutants,
            "survived_mutants": self.survived_mutants,
            "mutation_score_pct": self.mutation_score_pct,
            "escaped_examples": [e.to_dict() for e in self.escaped_examples],
            "outcomes": [o.to_dict() for o in self.outcomes],
        }


@dataclass(frozen=True, slots=True)
class TestTruthReport:
    """Combined static quality, diff weakening, and optional mutation report."""

    scanned_files: int
    scanned_tests: int
    findings: tuple[TestFinding, ...] = ()
    suppressed_findings: tuple[TestFinding, ...] = ()
    mutation_report: MutationReport | None = None
    recommendation: str = "PASS"  # "PASS" | "REVIEW_REQUIRED"

    @property
    def high_count(self) -> int:
        return sum(1 for f in self.findings if f.severity == "high")

    @property
    def medium_count(self) -> int:
        return sum(1 for f in self.findings if f.severity == "medium")

    @property
    def low_count(self) -> int:
        return sum(1 for f in self.findings if f.severity == "low")

    @property
    def exit_code(self) -> int:
        has_survived = bool(self.mutation_report and self.mutation_report.survived_mutants > 0)
        return 1 if (self.high_count > 0 or has_survived) else 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "scanned_files": self.scanned_files,
            "scanned_tests": self.scanned_tests,
            "recommendation": self.recommendation,
            "high_count": self.high_count,
            "medium_count": self.medium_count,
            "low_count": self.low_count,
            "findings": [f.to_dict() for f in self.findings],
            "suppressed_findings": [f.to_dict() for f in self.suppressed_findings],
            "mutation_report": self.mutation_report.to_dict() if self.mutation_report else None,
        }
