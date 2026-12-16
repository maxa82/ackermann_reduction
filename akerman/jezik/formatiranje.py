"""Ispis stabla formule sa zagradama."""

from __future__ import annotations

from akerman.jezik.formule import Binary, Equal, Formula, Negation, OPERATORS, Truth, Variable


def format_formula(formula: Formula) -> str:
    """Potpuno zagrađen zapis, bez dvosmislenosti o prioritetu veznika."""
    if isinstance(formula, Truth):
        return "true" if formula.value else "false"
    if isinstance(formula, Equal):
        return f"{formula.left} = {formula.right}"
    if isinstance(formula, Variable):
        return f"p{formula.number}"
    if isinstance(formula, Negation):
        return f"!({format_formula(formula.body)})"
    if isinstance(formula, Binary):
        return (f"({format_formula(formula.left)} {OPERATORS[formula.op]} "
                f"{format_formula(formula.right)})")
    raise TypeError(f"Nepoznata formula: {formula!r}")
