"""Ispis koraka redukcije i konačne KNF."""

from __future__ import annotations

from akerman.iskazna.kodiranje import Encoding
from akerman.iskazna.literali import literal_text
from akerman.iskazna.tranzitivnost import transitivity_clauses
from akerman.jezik.formatiranje import format_formula


def show_steps(encoding: Encoding) -> None:
    reduction = encoding.reduction
    print("\nPHI:", format_formula(reduction.original))
    print("\nOZNAKE PODTERAMA:")
    for term in reduction.terms:
        print(f"  {reduction.label_for[term]} predstavlja {term}")
    print("\nPHI_FLAT:", format_formula(reduction.flat))
    print("\nC (uslovi funkcijske konzistentnosti):")
    if not reduction.consistency:
        print("  true")
    for constraint in reduction.consistency:
        print(" ", format_formula(constraint.as_formula()))
    print("\nACK(PHI) = PHI_FLAT & C")
    print("\nISKAZNA SLOVA ZA JEDNAKOSTI:")
    for number in encoding.equality_ids.values():
        print(f"  p{number}: {encoding.cnf.names[number]}")
    print("\nENC(PHI_FLAT):", format_formula(encoding.propositional_flat))
    print("\nENC(C):")
    if not encoding.propositional_consistency:
        print("  true")
    for constraint in encoding.propositional_consistency:
        print(" ", format_formula(constraint))
    print("\nTR (klauze tranzitivnosti):")
    if len(reduction.labels) < 3:
        print("  true")
    for clause in transitivity_clauses(encoding.equality_ids, len(reduction.labels)):
        print("  (" + " | ".join(map(literal_text, clause)) + ")")
    print("\nPSI = ENC(PHI_FLAT) & ENC(C) & TR")
    print("\nCAJTINOVA POMOĆNA SLOVA:")
    for number, name in encoding.cnf.names.items():
        if number > len(encoding.equality_ids):
            print(f"  p{number}: {name}")
    print("\nKNF:")
    if not encoding.cnf.clauses:
        print("  true (prazna konjunkcija)")
    for clause in encoding.cnf.clauses:
        print("  (" + (" | ".join(map(literal_text, clause)) or "false") + ")")
