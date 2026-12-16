"""Prikupljanje različitih terma, od unutrašnjih ka spoljašnjim."""

from __future__ import annotations

from akerman.jezik.formule import Binary, Equal, Formula, Negation, Truth
from akerman.jezik.greske import FormulaError
from akerman.jezik.termi import Term


def collect_terms(formula: Formula) -> tuple[Term, ...]:
    """Svi različiti podtermi, u redosledu od unutrašnjih ka spoljašnjim."""
    terms: dict[Term, None] = {}

    def visit_term(term: Term) -> None:
        if term not in terms:
            for arg in term.args:
                visit_term(arg)
            terms[term] = None

    def visit(node: Formula) -> None:
        if isinstance(node, Equal):
            visit_term(node.left)
            visit_term(node.right)
        elif isinstance(node, Negation):
            visit(node.body)
        elif isinstance(node, Binary):
            visit(node.left)
            visit(node.right)
        elif not isinstance(node, Truth):
            raise FormulaError("Ulaz mora biti bazna jednakosna formula")

    visit(formula)
    return tuple(terms)
