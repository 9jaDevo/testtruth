"""Reproducible 50-test experiment: passing synthetic AI-style tests vs bug-catching reality."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from testtruth.analyzer import analyze_paths  # noqa: E402
from testtruth.mutator import run_mutation_verification  # noqa: E402

SAMPLE_SUT = '''def calculate_refund(order_amount: int, fee: int, is_vip: bool = False) -> dict:
    if order_amount <= 0:
        return {"status": "INVALID", "amount": 0}
    effective_fee = 0 if is_vip else fee
    payout = order_amount - effective_fee
    if payout < 0:
        return {"status": "REJECTED", "amount": 0}
    return {"status": "SUCCESS", "amount": payout}

def apply_discount(price: int, pct: int) -> int:
    if pct < 0 or pct > 100:
        return price
    return price - (price * pct // 100)
'''


def _build_50_passing_synthetic_tests() -> str:
    """Construct 50 passing tests (40 typical weak/shape checks + 10 exact domain assertions)."""
    lines = [
        "import unittest",
        "from billing_sut import apply_discount, calculate_refund",
        "",
        "class TestAISynthetic50(unittest.TestCase):",
    ]
    for i in range(1, 21):
        lines.extend([
            f"    def test_weak_not_none_{i:02d}(self):",
            f"        res = calculate_refund({1000 + i * 10}, 50)",
            "        assert res is not None",
            "",
        ])
    for i in range(21, 36):
        lines.extend([
            f"    def test_broad_type_check_{i:02d}(self):",
            f"        res = calculate_refund({500 + i}, 10)",
            "        assert isinstance(res, dict)",
            "        assert len(res) >= 0",
            "",
        ])
    for i in range(36, 41):
        lines.extend([
            f"    def test_vacuous_discount_{i:02d}(self):",
            f"        val = apply_discount({200 * i}, 10)",
            "        assert True",
            "",
        ])
    for i in range(41, 51):
        amt = 1000 + i * 50
        lines.extend([
            f"    def test_exact_refund_{i:02d}(self):",
            f"        res = calculate_refund({amt}, 100, is_vip=False)",
            "        assert res['status'] == 'SUCCESS'",
            f"        assert res['amount'] == {amt - 100}",
            "",
        ])
    return "\n".join(lines) + "\n"


def run_experiment(*, write: bool = False) -> dict:
    """Execute 50 tests under unittest, run TestTruth AST check, and run AST mutations."""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        sut = root / "billing_sut.py"
        tests = root / "test_synthetic_50.py"
        sut.write_text(SAMPLE_SUT, encoding="utf-8")
        tests.write_text(_build_50_passing_synthetic_tests(), encoding="utf-8")

        unit_proc = subprocess.run(
            [sys.executable, "-m", "unittest", str(tests)],
            cwd=str(root),
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        static_rep = analyze_paths([tests])
        mut_rep = run_mutation_verification(root, sut, tests, max_mutants=20)

    payload = {
        "experiment": "50_passing_synthetic_tests_audit",
        "total_tests": static_rep.scanned_tests,
        "unittest_passed": unit_proc.returncode == 0,
        "static_high_findings": static_rep.high_count,
        "static_total_findings": len(static_rep.findings),
        "mutants_total": mut_rep.total_mutants,
        "mutants_killed": mut_rep.killed_mutants,
        "mutants_survived": mut_rep.survived_mutants,
        "mutation_score_pct": mut_rep.mutation_score_pct,
        "escaped_examples": [e.to_dict() for e in mut_rep.escaped_examples],
    }
    if write:
        res_dir = Path(__file__).resolve().parent / "results"
        res_dir.mkdir(parents=True, exist_ok=True)
        (res_dir / "experiment_50_tests.json").write_text(
            json.dumps(payload, indent=2) + "\n", encoding="utf-8"
        )
    return payload


if __name__ == "__main__":
    out = run_experiment(write="--write" in sys.argv)
    print(
        f"50-Test Experiment: tests={out['total_tests']} | unittest_passed={out['unittest_passed']} | "
        f"static_findings={out['static_total_findings']} | "
        f"mutations={out['mutants_killed']}/{out['mutants_total']} killed ({out['mutation_score_pct']}%)"
    )
