"""Prevod jednakosti u iskazna slova i sastavljanje konačne KNF."""

from __future__ import annotations

import itertools
from dataclasses import dataclass

from akerman.iskazna.cajtin import Tseitin
from akerman.iskazna.knf import CNF
from akerman.iskazna.literali import Literal, negate
from akerman.iskazna.tranzitivnost import transitivity_clauses
from akerman.jezik.formule import Equal, Formula, Truth, Variable
from akerman.jezik.obilazak import transform_atoms
from akerman.redukcija.akerman import Reduction


@dataclass
class Encoding:
    reduction: Reduction
    cnf: CNF
    equality_ids: dict[tuple[int, int], int]
    propositional_flat: Formula
    propositional_consistency: tuple[Formula, ...]

    def statistics(self) -> dict:
        n = len(self.reduction.labels)
        return {
            "subterms": len(self.reduction.terms),
            "functional_applications": sum(bool(t.args) for t in self.reduction.terms),
            "consistency_constraints": len(self.reduction.consistency),
            "equality_variables": len(self.equality_ids),
            "tseitin_variables": self.cnf.nvars - len(self.equality_ids),
            "variables": self.cnf.nvars,
            "clauses": len(self.cnf.clauses),
            "clause_categories": dict(self.cnf.counts),
            "transitivity_clauses_expected": n * (n - 1) * (n - 2) // 2,
        }


def encode_to_cnf(reduction: Reduction) -> Encoding:
    cnf = CNF()
    labels = reduction.labels
    positions = {label: index for index, label in enumerate(labels)}
    equality_ids = {}
    for i, j in itertools.combinations(range(len(labels)), 2):
        equality_ids[(i, j)] = cnf.new_variable(f"{labels[i]} = {labels[j]}")

    def equality_literal(atom: Equal) -> Literal:
        i, j = positions[atom.left], positions[atom.right]
        return True if i == j else equality_ids[tuple(sorted((i, j)))]

    def encode_atom(atom: Equal) -> Formula:
        literal = equality_literal(atom)
        return Truth(literal) if isinstance(literal, bool) else Variable(literal)

    prop_flat = transform_atoms(reduction.flat, encode_atom)
    prop_consistency = tuple(transform_atoms(c.as_formula(), encode_atom)
                             for c in reduction.consistency)
    root = Tseitin(cnf).encode(prop_flat)
    cnf.add_clause([root], "root")

    # (a1 & ... & ak) -> r već je klauza (!a1 | ... | !ak | r).
    for constraint in reduction.consistency:
        clause = [negate(equality_literal(a)) for a in constraint.arguments]
        clause.append(equality_literal(constraint.result))
        cnf.add_clause(clause, "consistency")

    # Za svaku TROJKU potrebna su SVA TRI uslova, ne samo jedan smer.
    # To je ekvivalent svih uslova za uređene trojke nakon izbacivanja
    # tautologija i ponavljanja; refleksivnost/simetričnost su već ugrađene.
    for clause in transitivity_clauses(equality_ids, len(labels)):
        cnf.add_clause(clause, "transitivity")
    return Encoding(reduction, cnf, equality_ids, prop_flat, prop_consistency)
