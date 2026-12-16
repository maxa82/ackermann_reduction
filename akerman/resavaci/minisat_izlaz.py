"""Čitanje statusa i SAT dodele spoljašnjeg MiniSat-a."""

from __future__ import annotations

from akerman.resavaci.rezultat import SolverError, SolverResult


def parse_minisat_output(text: str, returncode: int, seconds: float) -> SolverResult:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if not lines:
        raise SolverError("MiniSat nije vratio rezultat")
    status = lines[0]
    if status in ("UNSAT", "UNSATISFIABLE"):
        if returncode not in (0, 20):
            raise SolverError(f"Neusaglašen MiniSat rezultat i kod {returncode}")
        return SolverResult("UNSAT", None, seconds)
    if status in ("INDET", "UNKNOWN", "INDETERMINATE"):
        return SolverResult("UNKNOWN", None, seconds)
    if status not in ("SAT", "SATISFIABLE") or returncode not in (0, 10):
        raise SolverError(f"Neispravan MiniSat rezultat: {status!r}, kod {returncode}")
    assignment = {}
    try:
        for line in lines[1:]:
            for token in line.split():
                if token != "v":
                    number = int(token)
                    if number:
                        variable, value = abs(number), number > 0
                        if variable in assignment and assignment[variable] != value:
                            raise ValueError("protivrečne vrednosti istog slova")
                        assignment[variable] = value
    except ValueError as error:
        raise SolverError(f"Neispravan MiniSat model: {error}") from error
    return SolverResult("SAT", assignment, seconds)
