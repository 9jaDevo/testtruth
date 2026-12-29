"""Before-vs-after AST semantic assertion strength and deleted-assertion diff checker."""

from __future__ import annotations

import ast
from pathlib import Path
import subprocess

from testtruth.models import TestFinding


def _classify_assert(node: ast.Assert) -> tuple[int, str]:
    """Return ``(strength_rank, label)``: 5=exact, 3=membership/range/type, 1=is-not-none, 0=vacuous."""
    test = node.test
    txt = ast.unparse(test)
    if isinstance(test, ast.Constant) and bool(test.value):
        return 0, f"vacuous ({txt})"
    if isinstance(test, ast.Compare) and len(test.ops) == 1:
        op, right = test.ops[0], test.comparators[0]
        if isinstance(op, ast.Eq):
            return 5, f"exact ({txt})"
        if isinstance(op, ast.IsNot) and isinstance(right, ast.Constant) and right.value is None:
            return 1, f"weak_not_none ({txt})"
        if isinstance(op, (ast.Lt, ast.LtE, ast.Gt, ast.GtE, ast.In, ast.NotIn, ast.NotEq)):
            return 3, f"broad ({txt})"
    if isinstance(test, ast.Call) and isinstance(test.func, ast.Name) and test.func.id in ("isinstance", "bool"):
        return 2, f"shape_only ({txt})"
    return 4, f"assertion ({txt})"


def _collect_test_signatures(source: str, filename: str) -> dict[str, list[tuple[int, int, str]]]:
    tree = ast.parse(source, filename=filename)
    out: dict[str, list[tuple[int, int, str]]] = {}
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
            entries: list[tuple[int, int, str]] = []
            for sub in ast.walk(node):
                if isinstance(sub, ast.Assert):
                    rank, label = _classify_assert(sub)
                    entries.append((sub.lineno, rank, label))
                elif (
                    isinstance(sub, ast.Call)
                    and isinstance(sub.func, ast.Attribute)
                    and sub.func.attr.startswith("assert")
                ):
                    attr = sub.func.attr
                    rank = 1 if attr in ("assertIsNotNone", "assertIsInstance") else (
                        5 if attr in ("assertEqual", "assertDictEqual", "assertListEqual") else 3
                    )
                    entries.append((sub.lineno, rank, f"{attr}(...)"))
            out[node.name] = entries
    return out


def _collect_skips(source: str, filename: str) -> dict[str, tuple[int, str]]:
    """Collect skip/xfail decorators or runtime skips per test function."""
    tree = ast.parse(source, filename=filename)
    skips: dict[str, tuple[int, str]] = {}
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
            for dec in node.decorator_list:
                txt = ast.unparse(dec)
                if any(k in txt.lower() for k in ("skip", "xfail")):
                    skips[node.name] = (dec.lineno, txt)
                    break
            if node.name not in skips:
                for sub in ast.walk(node):
                    if isinstance(sub, ast.Call):
                        ct = ast.unparse(sub.func)
                        if "pytest.skip" in ct or "skipTest" in ct:
                            skips[node.name] = (sub.lineno, ct)
                            break
    return skips


def diff_test_sources(
    old_source: str,
    new_source: str,
    *,
    file_path: str = "<diff>",
) -> list[TestFinding]:
    """Detect weakened assertions and deleted assertions across before/after Python test sources."""
    old_map = _collect_test_signatures(old_source, f"{file_path}@before")
    new_map = _collect_test_signatures(new_source, f"{file_path}@after")
    findings: list[TestFinding] = []

    for test_name, old_asserts in old_map.items():
        if test_name not in new_map:
            findings.append(
                TestFinding(
                    code="TT101",
                    severity="high",
                    category="deleted_test_or_assertion",
                    file_path=file_path,
                    line=old_asserts[0][0] if old_asserts else 1,
                    test_name=test_name,
                    message=f"Entire test function '{test_name}' (with {len(old_asserts)} assertion(s)) was removed",
                    suggestion="Restore test coverage or document intentional deprecation.",
                )
            )
            continue

        new_asserts = new_map[test_name]
        if len(new_asserts) < len(old_asserts):
            diff_n = len(old_asserts) - len(new_asserts)
            findings.append(
                TestFinding(
                    code="TT101",
                    severity="high",
                    category="deleted_assertions",
                    file_path=file_path,
                    line=new_asserts[0][0] if new_asserts else 1,
                    test_name=test_name,
                    message=f"{diff_n} assertion(s) removed from '{test_name}' ({len(old_asserts)} -> {len(new_asserts)})",
                    suggestion="Restore removed business assertions so regressions cannot pass silently.",
                )
            )

        old_ranks = sorted((r for _, r, _ in old_asserts), reverse=True)
        new_ranks = sorted((r for _, r, _ in new_asserts), reverse=True)
        for old_r, new_r in zip(old_ranks, new_ranks, strict=False):
            if new_r < old_r and old_r >= 4:
                old_lbl = next(lbl for _, r, lbl in old_asserts if r == old_r)
                new_ln, new_lbl = next((ln, lbl) for ln, r, lbl in new_asserts if r == new_r)
                findings.append(
                    TestFinding(
                        code="TT102",
                        severity="high",
                        category="assertion_weakened",
                        file_path=file_path,
                        line=new_ln,
                        test_name=test_name,
                        message=f"Exact assertion weakened in '{test_name}': {old_lbl} -> {new_lbl}",
                        suggestion="Keep exact expected value/status comparisons instead of broad ranges or not-None.",
                    )
                )

    old_skips = _collect_skips(old_source, f"{file_path}@before")
    new_skips = _collect_skips(new_source, f"{file_path}@after")
    for test_name, (ln, label) in new_skips.items():
        if test_name not in old_skips:
            findings.append(
                TestFinding(
                    code="TT103",
                    severity="medium",
                    category="skip_added_in_diff",
                    file_path=file_path,
                    line=ln,
                    test_name=test_name,
                    message=f"New unconditional skip/xfail added to '{test_name}': {label}",
                    suggestion="Avoid disabling existing verification in bug-fix PRs.",
                )
            )

    return findings


def diff_git_revision(repo_root: Path, git_ref: str = "HEAD~1") -> list[TestFinding]:
    """Compare modified Python test files in ``repo_root`` against ``git_ref``."""
    proc = subprocess.run(
        ["git", "diff", "--name-only", git_ref, "--", "*test_*.py"],
        cwd=str(repo_root),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"git diff failed for ref {git_ref!r}: {proc.stderr.strip()}")

    findings: list[TestFinding] = []
    for rel in [line.strip() for line in proc.stdout.splitlines() if line.strip()]:
        cand_path = repo_root / rel
        if not cand_path.exists():
            continue
        show = subprocess.run(
            ["git", "show", f"{git_ref}:{rel}"],
            cwd=str(repo_root),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        old_src = show.stdout if show.returncode == 0 else ""
        findings.extend(
            diff_test_sources(old_src, cand_path.read_text(encoding="utf-8"), file_path=rel)
        )
    return findings


def diff_test_files(old_path: Path, new_path: Path) -> list[TestFinding]:
    """Compare two Python test files and return assertion-weakening/deletion findings."""
    return diff_test_sources(
        old_path.read_text(encoding="utf-8"),
        new_path.read_text(encoding="utf-8"),
        file_path=str(new_path),
    )
