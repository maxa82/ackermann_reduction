"""Odgovor SAT rešavača i greške pri rešavanju."""

from __future__ import annotations

from dataclasses import dataclass


class SolverError(RuntimeError):
    pass


@dataclass
class SolverResult:
    status: str  # SAT, UNSAT ili UNKNOWN.
    assignment: dict[int, bool] | None
    seconds: float
