# Scope & Limitations

1. **Python Language Target:** Static AST rules, assertion diffs, and mutations target Python 3.10+ source and test files (`unittest` runner built in).
2. **Equivalent Mutants:** Some comparison boundary mutations on unused branches may be semantically equivalent; adjust `--max-mutants` or exclude non-functional helper modules.
3. **No Runtime Mock Tracing:** Excess-mocking heuristics count AST `@patch`/`MagicMock`/`monkeypatch` references statically.
