# Changelog

## [0.1.0] - 2026-12-29

### Added
- **Python AST Test Quality Analyzer (`analyzer.py`)**: detects missing assertions (`TT001`), weak existence/shape assertions (`TT002`), vacuous checks (`TT003`), excessive mocking (`TT004`), unexpected skips/xfails (`TT005`), exception swallowing (`TT006`), duplicated test clones (`TT007`), and documented `# testtruth: ignore[...] - reason` suppressions.
- **Diff-Aware Assertion Strength Analyzer (`diff_check.py`)**: detects deleted tests/assertions (`TT101`) and weakened comparisons like `== 200` -> `< 500` (`TT102`).
- **Controlled AST Mutation Verifier (`mutator.py`)**: injects arithmetic, comparison, integer constant, and return-value mutations inside isolated temporary copies and runs `unittest` to expose surviving bugs (`testtruth mutate`).
- **CLI (`testtruth`), GitHub Actions composite action (`action.yml`), and HTML dashboard (`testtruth demo --html`)**.
