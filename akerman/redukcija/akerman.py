"""Akermanova redukcija: oznake, spljoštena formula i uslovi."""

from __future__ import annotations

import itertools
from collections import defaultdict
from dataclasses import dataclass

from akerman.jezik.formule import Equal, Formula
from akerman.jezik.obilazak import transform_atoms
from akerman.jezik.termi import Term
from akerman.redukcija.konzistentnost import Consistency
from akerman.redukcija.podtermi import collect_terms


@dataclass
class Reduction:
    original: Formula
    terms: tuple[Term, ...]
    labels: tuple[Term, ...]
    label_for: dict[Term, Term]
    flat: Formula
    consistency: tuple[Consistency, ...]


def ackermann_reduce(formula: Formula) -> Reduction:
    terms = collect_terms(formula)
    used_names = {term.name for term in terms}
    label_for: dict[Term, Term] = {}
    next_label = 0
    for term in terms:
        if not term.args:
            label_for[term] = term
        else:
            while f"__ack{next_label}" in used_names:
                next_label += 1
            name = f"__ack{next_label}"
            next_label += 1
            used_names.add(name)
            label_for[term] = Term(name)
    flat = transform_atoms(formula, lambda atom: Equal(
        label_for[atom.left], label_for[atom.right]))
    groups: dict[tuple[str, int], list[Term]] = defaultdict(list)
    for term in terms:
        if term.args:
            groups[(term.name, len(term.args))].append(term)
    constraints = []
    for group in groups.values():
        for left, right in itertools.combinations(group, 2):
            arguments = tuple(Equal(label_for[a], label_for[b])
                              for a, b in zip(left.args, right.args))
            constraints.append(Consistency(
                arguments, Equal(label_for[left], label_for[right])))
    return Reduction(formula, terms, tuple(label_for[t] for t in terms),
                     label_for, flat, tuple(constraints))
