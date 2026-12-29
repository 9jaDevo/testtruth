---
name: Good first issue / enhancement
about: Propose a new AST anti-pattern rule, diff weakening check, or mutation operator
title: ""
labels: ["good first issue", "help wanted"]
---

## Goal

Describe the test-quality rule, diff rule, or mutation check to add.

## Acceptance criteria

- Zero external runtime dependencies (Python 3.10+ stdlib only)
- Unit tests with positive matches and false-positive negative controls passing under `python -X warn_default_encoding -W error::EncodingWarning -W error::ResourceWarning -m unittest discover -s tests -v`
- README or docs updated if a new `TT*` diagnostic code is added
