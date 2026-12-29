"""testtruth: Python AST semantic test quality and controlled mutation verifier."""

from testtruth._version import __version__
from testtruth.analyzer import analyze_paths, analyze_source
from testtruth.diff_check import diff_git_revision, diff_test_files, diff_test_sources
from testtruth.models import MutantOutcome, MutationReport, TestFinding, TestTruthReport
from testtruth.mutator import run_mutation_verification
from testtruth.reporter import (
    format_github_annotations,
    format_markdown_report,
    format_text_report,
    render_testtruth_html,
)

__all__ = [
    "MutantOutcome",
    "MutationReport",
    "TestFinding",
    "TestTruthReport",
    "__version__",
    "analyze_paths",
    "analyze_source",
    "diff_git_revision",
    "diff_test_files",
    "diff_test_sources",
    "format_github_annotations",
    "format_markdown_report",
    "format_text_report",
    "render_testtruth_html",
    "run_mutation_verification",
]
