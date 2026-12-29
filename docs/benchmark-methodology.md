# Verification Methodology (`testtruth demo`)

`testtruth demo` compares two syntactically valid test suites on the same refund calculation service (`refund_service.py`):
1. **Weak AI-Style Suite:** Calls `process_refund(5000, 100)` and asserts `result is not None`, `result["status"] != "ERROR"`, and `assert True`. All `unittest` cases pass `100%`.
2. **Strong Business-Invariant Suite:** Asserts exact status `"SUCCESS"`, exact payout amount `4900`, and boundary cases `<= 0` / negative payout. All `unittest` cases also pass `100%`.
3. **Outcome:** Runs targeted AST mutations (`order_amount <= 0`, `order_amount - fee -> order_amount + fee`, `payout < 0`, return value corruption) against both suites and reports exact escaped bug counts and static findings.
