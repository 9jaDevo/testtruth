# Architecture Decision Records (ADRs)

## ADR-001: Zero-LLM Offline AST + Controlled Mutation Architecture

- **Decision:** Implement assertion-strength ranking, duplicate test fingerprinting, and targeted AST mutation entirely in Python stdlib (`ast`, `hashlib`, `unittest`).
- **Consequence:** Runs offline in milliseconds for static/diff checks without API latency or hallucinated code-review comments.

## ADR-002: Isolated Temporary Workspace Copy During Mutation Testing

- **Decision:** Always copy the project tree into a `TemporaryDirectory()` before mutating `target_source` and executing tests.
- **Consequence:** Original working files are never modified even on crashes or timeouts.
