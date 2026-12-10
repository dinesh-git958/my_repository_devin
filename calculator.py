#!/usr/bin/env python3
"""A simple command-line calculator.

Supports +, -, *, /, //, %, ** and parentheses.
Expressions are evaluated safely via the ``ast`` module - no eval().

Usage:
    python calculator.py              # interactive REPL
    python calculator.py "2 + 3 * 4"  # evaluate a single expression
"""

import ast
import operator
import sys

BIN_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

UNARY_OPS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}

HELP_TEXT = """\
Supported operators:
    +   addition
    -   subtraction
    *   multiplication
    /   division (float)
    //  floor division
    %   modulo
    **  exponentiation
    ( ) grouping

Examples:  2 + 3 * 4   (2 + 3) * 4   2 ** 10   10 / 4
Type 'help' for this message, 'quit' or 'exit' to leave."""


class CalculationError(Exception):
    """Raised when an expression cannot be evaluated."""


def _eval_node(node):
    if isinstance(node, ast.Expression):
        return _eval_node(node.body)
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return node.value
        raise CalculationError("only numbers are allowed")
    if isinstance(node, ast.BinOp):
        op = BIN_OPS.get(type(node.op))
        if op is None:
            raise CalculationError(f"unsupported operator: {type(node.op).__name__}")
        try:
            return op(_eval_node(node.left), _eval_node(node.right))
        except ZeroDivisionError:
            raise CalculationError("division by zero")
    if isinstance(node, ast.UnaryOp):
        op = UNARY_OPS.get(type(node.op))
        if op is None:
            raise CalculationError(f"unsupported unary operator: {type(node.op).__name__}")
        return op(_eval_node(node.operand))
    raise CalculationError(f"unsupported expression: {type(node).__name__}")


def evaluate(expression):
    """Evaluate a math expression string and return the numeric result."""
    if not expression or not expression.strip():
        raise CalculationError("empty expression")
    try:
        tree = ast.parse(expression.strip(), mode="eval")
    except SyntaxError as exc:
        raise CalculationError(f"syntax error: {exc.msg}") from exc
    return _eval_node(tree)


def _format_result(value):
    if isinstance(value, float) and value.is_integer():
        return int(value)
    return value


def main(argv):
    if len(argv) > 1:
        expr = " ".join(argv[1:])
        try:
            print(_format_result(evaluate(expr)))
        except CalculationError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 1
        return 0

    print("Python Calculator - type 'help' for usage, 'quit' to exit.")
    while True:
        try:
            line = input(">>> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not line:
            continue
        lowered = line.lower()
        if lowered in {"quit", "exit"}:
            break
        if lowered == "help":
            print(HELP_TEXT)
            continue
        try:
            print(_format_result(evaluate(line)))
        except CalculationError as exc:
            print(f"Error: {exc}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
