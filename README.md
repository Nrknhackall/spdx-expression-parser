# SPDX Expression Parser

Parse a compound SPDX license expression into JSON syntax tree form. Supports identifiers, parentheses, `WITH`, `AND`, and `OR` with standard precedence. It validates syntax only; it does not verify identifiers against a changing SPDX registry.

```powershell
python spdx_expression_parser.py "MIT OR (Apache-2.0 AND BSD-3-Clause)"
```

Requires Python 3.10+ and the standard library only. Exit status is 0 for syntactically valid expressions and 1 for syntax errors.

Run tests with `python -m unittest discover -s tests -v`.
