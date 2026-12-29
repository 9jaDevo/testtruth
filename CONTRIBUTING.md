# Contributing to `testtruth`

Contributions of new Python AST anti-pattern checks, assertion-weakening diff rules, mutation operators, and pytest/CI format adapters are welcome!

```bash
pip install --no-deps -e .
python -X warn_default_encoding -W error::EncodingWarning -W error::ResourceWarning -m unittest discover -s tests -v
```
