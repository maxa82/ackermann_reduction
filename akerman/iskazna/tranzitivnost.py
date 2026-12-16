"""Tri klauze tranzitivnosti za svaku trojku oznaka."""

from __future__ import annotations

import itertools


def transitivity_clauses(equality_ids: dict[tuple[int, int], int], size: int):
    """Po tri klauze za svaku neuređenu trojku različitih oznaka."""
    for i, j, k in itertools.combinations(range(size), 3):
        ij, ik, jk = equality_ids[i, j], equality_ids[i, k], equality_ids[j, k]
        yield [-ij, -jk, ik]
        yield [-ij, -ik, jk]
        yield [-ik, -jk, ij]
