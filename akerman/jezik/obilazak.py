"""Zamena jednakosnih atoma uz očuvanje strukture formule."""

from __future__ import annotations

from akerman.jezik.formule import Binary, Equal, Formula, Negation, Truth, Variable


def transform_atoms(formula: Formula, replace) -> Formula:
    """Zamena jednakosnih atoma uz očuvanje svih iskaznih veznika."""
    if isinstance(formula, Equal):
        return replace(formula)
    if isinstance(formula, (Truth, Variable)):
        return formula
    if isinstance(formula, Negation):
        return Negation(transform_atoms(formula.body, replace))
    if isinstance(formula, Binary):
        return Binary(formula.op, transform_atoms(formula.left, replace),
                      transform_atoms(formula.right, replace))
    raise TypeError(formula)
