"""Jedan uslov funkcijske konzistentnosti i njegova implikacija."""

from __future__ import annotations

from dataclasses import dataclass

from akerman.jezik.formule import Binary, Equal, Formula, Truth


@dataclass(frozen=True)
class Consistency:
    arguments: tuple[Equal, ...]
    result: Equal

    def as_formula(self) -> Formula:
        antecedent: Formula = Truth(True)
        for atom in self.arguments:
            antecedent = atom if isinstance(antecedent, Truth) else Binary(
                "and", antecedent, atom)
        return Binary("implies", antecedent, self.result)
