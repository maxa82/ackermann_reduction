"""Konačna struktura i izračunavanje vrednosti terma i formula."""

from __future__ import annotations

from dataclasses import dataclass, field

from akerman.jezik.formule import Binary, Equal, Formula, Negation, Truth
from akerman.jezik.termi import Term


@dataclass
class FunctionModel:
    arity: int
    table: dict[tuple[int, ...], int] = field(default_factory=dict)
    default: int = 0


@dataclass
class FiniteModel:
    domain: tuple[int, ...]
    constants: dict[str, int]
    functions: dict[str, FunctionModel]
    term_values: dict[Term, int]

    def evaluate_term(self, term: Term) -> int:
        if not term.args:
            return self.constants[term.name]
        function = self.functions[term.name]
        args = tuple(self.evaluate_term(arg) for arg in term.args)
        return function.table.get(args, function.default)

    def evaluate(self, formula: Formula) -> bool:
        if isinstance(formula, Truth):
            return formula.value
        if isinstance(formula, Equal):
            return self.evaluate_term(formula.left) == self.evaluate_term(formula.right)
        if isinstance(formula, Negation):
            return not self.evaluate(formula.body)
        if isinstance(formula, Binary):
            left, right = self.evaluate(formula.left), self.evaluate(formula.right)
            return {"and": left and right, "or": left or right,
                    "implies": (not left) or right, "iff": left == right}[formula.op]
        raise TypeError("Očekivana je jednakosna formula")

    def as_dict(self) -> dict:
        return {
            "domain": list(self.domain), "constants": self.constants,
            "functions": {
                name: {"arity": f.arity, "default": f.default,
                       "table": [{"arguments": list(args), "value": value}
                                 for args, value in sorted(f.table.items())]}
                for name, f in self.functions.items()
            },
            "term_values": {str(t): value for t, value in self.term_values.items()},
        }
