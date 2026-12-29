# Diagnostic Rules

| Code | Severity | Meaning |
|---|---|---|
| `TT001` | High | Missing assertions in `def test_*` |
| `TT002` | High | Weak existence/shape/broad status assertion (`is not None`, `isinstance`, `status_code < 500`) |
| `TT003` | High | Vacuous assertion (`assert True`, `assert x == x`) |
| `TT004` | Medium | Excessive mocking relative to domain assertions |
| `TT005` | Medium | Unexpected skip/xfail disabling verification |
| `TT006` | High | Exception swallowing (`except Exception: pass`) |
| `TT007` | Low | Duplicated identical test body clone |
| `TT101` | High | Assertion(s) or test deleted between baseline and candidate |
| `TT102` | High | Exact assertion weakened (e.g. `== 200` -> `< 500`) |
