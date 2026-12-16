"""Redosled matematičkih transformacija: eliminacija funkcija, pa prevod u KNF."""

from __future__ import annotations

from akerman.iskazna.kodiranje import Encoding, encode_to_cnf
from akerman.jezik.formule import Formula
from akerman.redukcija.akerman import ackermann_reduce


def reduce_formula(formula: Formula) -> Encoding:
    """Ceo postupak redukcije, bez pozivanja SAT rešavača."""
    return encode_to_cnf(ackermann_reduce(formula))
