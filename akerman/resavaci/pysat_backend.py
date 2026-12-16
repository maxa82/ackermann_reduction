"""Poziv MiniSat22 kroz Python biblioteku PySAT."""

from __future__ import annotations

import time

from akerman.iskazna.knf import CNF
from akerman.resavaci.rezultat import SolverError, SolverResult


def solve_pysat(cnf: CNF) -> SolverResult:
    try:
        from pysat.solvers import Minisat22
    except ImportError as error:
        raise SolverError("Nedostaje PySAT. Instalacija: "
                          "python -m pip install -r requirements.txt") from error
    start = time.perf_counter()
    with Minisat22(bootstrap_with=cnf.clauses) as solver:
        answer = solver.solve()
        raw_model = solver.get_model() if answer is True else None
    seconds = time.perf_counter() - start
    if answer is None:
        return SolverResult("UNKNOWN", None, seconds)
    if answer is False:
        return SolverResult("UNSAT", None, seconds)
    if raw_model is None:
        raise SolverError("SAT rešavač nije vratio model")
    return SolverResult("SAT", {abs(x): x > 0 for x in raw_model}, seconds)
