"""Od iskazne dodele do proverenog modela izvorne formule."""

from __future__ import annotations

from akerman.iskazna.kodiranje import Encoding
from akerman.model.interpretacija import FiniteModel, FunctionModel
from akerman.model.klase import UnionFind
from akerman.resavaci.rezultat import SolverError


def reconstruct_model(encoding: Encoding, assignment: dict[int, bool]) -> FiniteModel:
    cnf, reduction = encoding.cnf, encoding.reduction
    relevant = {abs(x) for clause in cnf.clauses for x in clause}
    if relevant - assignment.keys():
        raise SolverError("Rešavač je vratio nepotpun model za promenljive iz KNF")
    values = {number: assignment.get(number, False) for number in cnf.names}
    if not all(any(values[abs(x)] == (x > 0) for x in clause) for clause in cnf.clauses):
        raise SolverError("Vraćena valuacija ne zadovoljava generisanu KNF")

    uf = UnionFind(len(reduction.labels))
    for (i, j), number in encoding.equality_ids.items():
        if values[number]:
            uf.union(i, j)
    roots: dict[int, int] = {}
    classes = []
    for i in range(len(reduction.labels)):
        root = uf.find(i)
        if root not in roots:
            roots[root] = len(roots)
        classes.append(roots[root])
    for (i, j), number in encoding.equality_ids.items():
        if values[number] != (classes[i] == classes[j]):
            raise SolverError("Valuacija jednakosti ne određuje relaciju ekvivalencije")

    term_values = {term: classes[i] for i, term in enumerate(reduction.terms)}
    constants = {term.name: value for term, value in term_values.items() if not term.args}
    functions: dict[str, FunctionModel] = {}
    for term, value in term_values.items():
        if term.args:
            function = functions.setdefault(term.name, FunctionModel(len(term.args)))
            args = tuple(term_values[arg] for arg in term.args)
            if args in function.table and function.table[args] != value:
                raise SolverError("Narušena je funkcijska konzistentnost")
            function.table[args] = value
    model = FiniteModel(tuple(range(max(1, len(roots)))), constants, functions, term_values)
    if any(model.evaluate_term(t) != value for t, value in term_values.items()):
        raise SolverError("Rekonstruisane funkcije ne daju očekivane vrednosti terama")
    if not model.evaluate(reduction.original):
        raise SolverError("Rekonstruisani model ne zadovoljava polaznu formulu")
    return model
