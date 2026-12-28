"""Parse SPDX license expressions into a small JSON abstract syntax tree."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9.+:-]*")
OPERATORS = {"AND", "OR", "WITH", "and", "or", "with"}


def tokenize(expression: str) -> list[str]:
    tokens: list[str] = []
    position = 0
    while position < len(expression):
        if expression[position].isspace():
            position += 1
            continue
        if expression[position] in "()":
            tokens.append(expression[position])
            position += 1
            continue
        match = TOKEN.match(expression, position)
        if not match:
            raise ValueError(f"unexpected character {expression[position]!r} at offset {position}")
        tokens.append(match.group())
        position = match.end()
    if not tokens:
        raise ValueError("expression is empty")
    return tokens


class Parser:
    def __init__(self, tokens: list[str]):
        self.tokens = tokens
        self.index = 0

    def peek(self) -> str | None:
        return self.tokens[self.index] if self.index < len(self.tokens) else None

    def take(self) -> str:
        token = self.peek()
        if token is None:
            raise ValueError("unexpected end of expression")
        self.index += 1
        return token

    def parse(self) -> dict[str, Any]:
        result = self.parse_or()
        if self.peek() is not None:
            raise ValueError(f"unexpected token {self.peek()!r}")
        return result

    def parse_or(self) -> dict[str, Any]:
        operands = [self.parse_and()]
        while self.peek() in {"OR", "or"}:
            self.take()
            operands.append(self.parse_and())
        return operands[0] if len(operands) == 1 else {"operator": "OR", "operands": operands}

    def parse_and(self) -> dict[str, Any]:
        operands = [self.parse_with()]
        while self.peek() in {"AND", "and"}:
            self.take()
            operands.append(self.parse_with())
        return operands[0] if len(operands) == 1 else {"operator": "AND", "operands": operands}

    def parse_with(self) -> dict[str, Any]:
        parenthesized = self.peek() == "("
        primary = self.parse_primary()
        if self.peek() in {"WITH", "with"}:
            self.take()
            if parenthesized or "id" not in primary:
                raise ValueError("WITH must follow a single license identifier without parentheses")
            exception = self.take()
            if exception in OPERATORS or exception in {"(", ")"}:
                raise ValueError("WITH requires an exception identifier")
            primary = {"license": primary["id"], "exception": exception}
        return primary

    def parse_primary(self) -> dict[str, Any]:
        token = self.take()
        if token == "(":
            nested = self.parse_or()
            if self.peek() != ")":
                raise ValueError("missing closing parenthesis")
            self.take()
            return nested
        if token == ")":
            raise ValueError("unexpected closing parenthesis")
        if token in OPERATORS:
            raise ValueError(f"operator {token} has no left operand")
        return {"id": token}


def parse_expression(expression: str) -> dict[str, Any]:
    try:
        return Parser(tokenize(expression)).parse()
    except RecursionError as exc:
        raise ValueError("expression nesting exceeds the parser limit") from exc


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Parse SPDX expression syntax without fetching an ID database")
    parser.add_argument("expression", help="license expression, e.g. 'MIT OR (Apache-2.0 AND BSD-3-Clause)'")
    args = parser.parse_args(argv)
    try:
        result = parse_expression(args.expression)
    except ValueError as exc:
        print(f"syntax error: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
