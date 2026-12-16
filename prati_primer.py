"""Čitaj ovaj fajl prvi. Pokretanje posle instalacije: python prati_primer.py"""

from akerman.jezik.parser import parse_formula
from akerman.redukcija.akerman import ackermann_reduce
from akerman.iskazna.kodiranje import encode_to_cnf
from akerman.resavaci.pysat_backend import solve_pysat
from akerman.model.rekonstrukcija import reconstruct_model
from akerman.izlaz.koraci import show_steps
from akerman.izlaz.model import show_model


def main() -> None:
    # Za drugi prolaz probaj "a=b & f(a)!=f(b)" i prati zašto dobijaš UNSAT.
    text = "a=b & a!=c & f(a)=c & f(b)=c"

    # 1. Od stringa do stabla formule. Parser interno poziva tokenize().
    formula = parse_formula(text)

    # 2. Od funkcijskih primena do oznaka i uslova njihove konzistentnosti.
    reduction = ackermann_reduce(formula)

    # 3. Jednakosti postaju iskazna slova. Za prop_flat koristimo Cajtina,
    #    a uslove konzistentnosti i tranzitivnosti dodajemo direktno kao klauze.
    encoding = encode_to_cnf(reduction)
    show_steps(encoding)

    # 4. MiniSat-u su sada dovoljne klauze.
    result = solve_pysat(encoding.cnf)
    print("REZULTAT:", result.status)

    # 5. Za SAT, dodelu iskaznim slovima pretvaramo u model početne formule.
    if result.status == "SAT":
        model = reconstruct_model(encoding, result.assignment)
        show_model(model)


if __name__ == "__main__":
    main()
