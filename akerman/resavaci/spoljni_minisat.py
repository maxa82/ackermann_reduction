"""Poziv zasebnog programa MiniSat nad DIMACS datotekom."""

from __future__ import annotations

import subprocess
import tempfile
import time
from pathlib import Path

from akerman.iskazna.knf import CNF
from akerman.resavaci.minisat_izlaz import parse_minisat_output
from akerman.resavaci.rezultat import SolverError, SolverResult


def solve_external_minisat(cnf: CNF, executable: str = "minisat") -> SolverResult:
    with tempfile.TemporaryDirectory(prefix="ackermann-") as folder:
        input_file, result_file = Path(folder) / "input.cnf", Path(folder) / "result.txt"
        input_file.write_text(cnf.dimacs(), encoding="utf-8")
        start = time.perf_counter()
        try:
            process = subprocess.run([executable, str(input_file), str(result_file)],
                                     capture_output=True, text=True, check=False)
        except FileNotFoundError as error:
            raise SolverError(f"MiniSat izvršni fajl nije pronađen: {executable}") from error
        seconds = time.perf_counter() - start
        if not result_file.exists():
            detail = (process.stderr or process.stdout).strip()
            raise SolverError(f"MiniSat nije napravio izlazni fajl "
                              f"(kod {process.returncode}). {detail}")
        return parse_minisat_output(result_file.read_text(encoding="utf-8"),
                                    process.returncode, seconds)
