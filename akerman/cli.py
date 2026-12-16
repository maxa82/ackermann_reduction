"""Komandna linija: ulaz, redukcija, izbor rešavača i prikaz rezultata."""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

from akerman.izlaz.izvoz import export_data
from akerman.izlaz.koraci import show_steps
from akerman.izlaz.model import show_model
from akerman.jezik.greske import FormulaError
from akerman.jezik.parser import parse_formula
from akerman.model.rekonstrukcija import reconstruct_model
from akerman.resavaci.pysat_backend import solve_pysat
from akerman.resavaci.rezultat import SolverError
from akerman.resavaci.spoljni_minisat import solve_external_minisat
from akerman.tok import reduce_formula


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Akermanova redukcija baznih jednakosnih formula na SAT.",
        epilog="Primer: python ackermann_sat.py 'a=b & f(a)!=f(b)' --show-steps")
    parser.add_argument("formula", nargs="?", help="formula između navodnika")
    parser.add_argument("-f", "--file", help="UTF-8 fajl sa formulom; '-' za standardni ulaz")
    parser.add_argument("--backend", choices=("pysat", "minisat"), default="pysat")
    parser.add_argument("--minisat", default="minisat", help="putanja do MiniSat izvršnog fajla")
    parser.add_argument("--dimacs", type=Path, help="sačuvaj KNF u DIMACS formatu")
    parser.add_argument("--json", type=Path, help="sačuvaj korake, KNF i rezultat u JSON formatu")
    parser.add_argument("--show-steps", action="store_true", help="prikaži sve korake redukcije")
    parser.add_argument("--model", action="store_true", help="prikaži rekonstruisani model")
    parser.add_argument("--cnf-only", action="store_true", help="generiši KNF bez rešavača")
    args = parser.parse_args(argv)
    if (args.formula is None) == (args.file is None):
        parser.error("Zadaj tačno jedan ulaz: formulu ili --file")
    try:
        text = args.formula
        if args.file is not None:
            text = sys.stdin.read() if args.file == "-" else Path(args.file).read_text(encoding="utf-8")
        start = time.perf_counter()
        encoding = reduce_formula(parse_formula(text))
        reduction_seconds = time.perf_counter() - start
        if args.show_steps:
            show_steps(encoding)
        if args.dimacs:
            args.dimacs.write_text(encoding.cnf.dimacs(), encoding="utf-8")
            print(f"DIMACS: {args.dimacs}")
        stats = encoding.statistics()
        print(f"Podtermi: {stats['subterms']}; iskazna slova: {stats['variables']}; "
              f"klauze: {stats['clauses']}")
        print(f"Vreme redukcije: {reduction_seconds:.6f} s")
        result, model = None, None
        if not args.cnf_only:
            result = (solve_pysat(encoding.cnf) if args.backend == "pysat" else
                      solve_external_minisat(encoding.cnf, args.minisat))
            print(f"REZULTAT: {result.status}")
            print(f"Vreme SAT rešavanja: {result.seconds:.6f} s")
            if result.status == "SAT":
                model = reconstruct_model(encoding, result.assignment)
                if args.model:
                    show_model(model)
        if args.json:
            args.json.write_text(json.dumps(export_data(encoding, result, model,
                                                       reduction_seconds),
                                            ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(f"JSON: {args.json}")
        return 3 if result is not None and result.status == "UNKNOWN" else 0
    except (FormulaError, SolverError, OSError, UnicodeError) as error:
        print(f"Greška: {error}", file=sys.stderr)
        return 2
    except RecursionError:
        print("Greška: formula je preduboko ugnježdena za rekurzivni parser.", file=sys.stderr)
        return 2
