"""Cajtinova transformacija iskaznog stabla u klauze."""

from __future__ import annotations

from akerman.iskazna.knf import CNF
from akerman.iskazna.literali import Literal, literal_text, negate
from akerman.jezik.formule import Binary, Formula, Negation, OPERATORS, Truth, Variable


class Tseitin:
    def __init__(self, cnf: CNF):
        self.cnf = cnf
        self.cache: dict[Formula, Literal] = {}

    def encode(self, formula: Formula) -> Literal:
        if formula in self.cache:
            return self.cache[formula]
        if isinstance(formula, Truth):
            result: Literal = formula.value
        elif isinstance(formula, Variable):
            result = formula.number
        elif isinstance(formula, Negation):
            result = negate(self.encode(formula.body))
        elif isinstance(formula, Binary):
            a, b = self.encode(formula.left), self.encode(formula.right)
            p = self.cnf.new_variable(
                f"Cajtin: {literal_text(a)} {OPERATORS[formula.op]} {literal_text(b)}")
            na, nb = negate(a), negate(b)
            gates = {
                "and": [[-p, a], [-p, b], [p, na, nb]],
                "or": [[p, na], [p, nb], [-p, a, b]],
                "implies": [[p, a], [p, nb], [-p, na, b]],
                "iff": [[-p, na, b], [-p, a, nb], [p, a, b], [p, na, nb]],
            }
            for clause in gates[formula.op]:
                self.cnf.add_clause(clause, "tseitin")
            result = p
        else:
            raise TypeError("Cajtinova transformacija očekuje iskaznu formulu")
        self.cache[formula] = result
        return result
