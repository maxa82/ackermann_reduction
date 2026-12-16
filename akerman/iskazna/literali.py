"""Oznaka, negacija i tekstualni prikaz iskaznog literala."""

from __future__ import annotations


Literal = int | bool


def negate(literal: Literal) -> Literal:
    # bool je potklasa int: mora se razlikovati od numerisanog literala 1.
    return not literal if isinstance(literal, bool) else -literal


def literal_text(literal: Literal) -> str:
    if isinstance(literal, bool):
        return "true" if literal else "false"
    return f"p{literal}" if literal > 0 else f"!p{-literal}"
