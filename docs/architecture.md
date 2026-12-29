# Architecture

```mermaid
flowchart LR
    T["Python Tests / Before-After Diff"] --> ANA["analyzer.py (AST rules TT001-TT007 & suppressions)"]
    T --> DIF["diff_check.py (Assertion strength rank TT101-TT102)"]
    SUT["Target Python Module"] --> MUT["mutator.py (Isolated Temp Copy + AST Mutants + unittest)"]
    ANA --> RPT["reporter.py (Text / Markdown / GitHub Annotations / HTML)"]
    DIF --> RPT
    MUT --> RPT
```
