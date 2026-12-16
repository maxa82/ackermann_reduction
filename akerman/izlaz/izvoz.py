"""Priprema podataka za izvoz u JSON."""

from __future__ import annotations

from akerman.iskazna.kodiranje import Encoding
from akerman.iskazna.tranzitivnost import transitivity_clauses
from akerman.jezik.formatiranje import format_formula
from akerman.model.interpretacija import FiniteModel
from akerman.resavaci.rezultat import SolverResult


def export_data(encoding: Encoding, result: SolverResult | None,
                model: FiniteModel | None, reduction_seconds: float) -> dict:
    reduction = encoding.reduction
    return {
        "phi": format_formula(reduction.original),
        "labels": [{"term": str(t), "label": str(reduction.label_for[t])}
                   for t in reduction.terms],
        "phi_flat": format_formula(reduction.flat),
        "consistency": [format_formula(c.as_formula()) for c in reduction.consistency],
        "enc_phi_flat": format_formula(encoding.propositional_flat),
        "enc_consistency": [format_formula(c) for c in encoding.propositional_consistency],
        "psi": {
            "conjuncts": [format_formula(encoding.propositional_flat)] +
                         [format_formula(c) for c in encoding.propositional_consistency],
            "transitivity_clauses": list(transitivity_clauses(
                encoding.equality_ids, len(reduction.labels))),
        },
        "variables": encoding.cnf.names, "clauses": encoding.cnf.clauses,
        "statistics": encoding.statistics(), "reduction_seconds": reduction_seconds,
        "result": None if result is None else {
            "status": result.status, "seconds": result.seconds,
            "assignment": result.assignment,
        },
        "model": None if model is None else model.as_dict(),
    }
