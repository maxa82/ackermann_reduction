"""Parsiranje niza tokena u sintaksno stablo formule."""

from __future__ import annotations

from akerman.jezik.formule import Binary, Equal, Formula, Negation, Truth
from akerman.jezik.greske import syntax_error
from akerman.jezik.lekser import Token, tokenize
from akerman.jezik.termi import Term


class Parser:
    def __init__(self, text: str):
        self.text = text
        self.tokens = tokenize(text)
        self.index = 0
        self.arities: dict[str, int] = {}

    @property
    def current(self) -> Token:
        return self.tokens[self.index]

    def accept(self, kind: str) -> Token | None:
        if self.current.kind == kind:
            token = self.current
            self.index += 1
            return token
        return None

    def expect(self, kind: str, message: str) -> Token:
        token = self.accept(kind)
        if token is None:
            raise syntax_error(self.text, self.current.position, message)
        return token

    def parse(self) -> Formula:
        formula = self.parse_iff()
        self.expect("EOF", "Neočekivan nastavak posle formule")
        return formula

    def parse_iff(self) -> Formula:
        formula = self.parse_implies()
        while self.accept("IFF"):
            formula = Binary("iff", formula, self.parse_implies())
        return formula

    def parse_implies(self) -> Formula:
        formula = self.parse_or()
        if self.accept("IMPLIES"):
            return Binary("implies", formula, self.parse_implies())
        return formula

    def parse_or(self) -> Formula:
        formula = self.parse_and()
        while self.accept("OR"):
            formula = Binary("or", formula, self.parse_and())
        return formula

    def parse_and(self) -> Formula:
        formula = self.parse_unary()
        while self.accept("AND"):
            formula = Binary("and", formula, self.parse_unary())
        return formula

    def parse_unary(self) -> Formula:
        if self.accept("NOT"):
            return Negation(self.parse_unary())
        if self.accept("LPAREN"):
            formula = self.parse_iff()
            self.expect("RPAREN", "Očekivana je zatvorena zagrada")
            return formula
        if self.accept("TRUE"):
            return Truth(True)
        if self.accept("FALSE"):
            return Truth(False)
        left = self.parse_term()
        if self.accept("EQ"):
            return Equal(left, self.parse_term())
        if self.accept("NEQ"):
            return Negation(Equal(left, self.parse_term()))
        raise syntax_error(self.text, self.current.position,
                           "Očekivana je jednakost '=' ili nejednakost '!='")

    def parse_term(self) -> Term:
        token = self.expect("ID", "Očekivan je simbol konstante ili funkcije")
        args = []
        if self.accept("LPAREN"):
            if not self.accept("RPAREN"):
                args.append(self.parse_term())
                while self.accept("COMMA"):
                    args.append(self.parse_term())
                self.expect("RPAREN", "Očekivana je zatvorena zagrada u termu")
        arity = len(args)
        if token.text in self.arities and self.arities[token.text] != arity:
            raise syntax_error(self.text, token.position,
                               f"Simbol '{token.text}' korišćen je sa arnostima "
                               f"{self.arities[token.text]} i {arity}")
        self.arities[token.text] = arity
        return Term(token.text, tuple(args))


def parse_formula(text: str) -> Formula:
    return Parser(text).parse()
