"""Leksička analiza: od ulaznog teksta do tokena."""

from __future__ import annotations

import re
from dataclasses import dataclass

from akerman.jezik.greske import syntax_error


@dataclass(frozen=True)
class Token:
    kind: str
    text: str
    position: int


TOKEN_PATTERN = re.compile(
    r"(?P<SPACE>\s+)|(?P<COMMENT>\#[^\n]*)"
    r"|(?P<IFF><->|<=>|↔)|(?P<IMPLIES>->|=>|→)"
    r"|(?P<NEQ>!=|≠)|(?P<EQ>==|=)"
    r"|(?P<AND>&&|&|∧)|(?P<OR>\|\||\||∨)"
    r"|(?P<NOT>!|~|¬)|(?P<LPAREN>\()|(?P<RPAREN>\))"
    r"|(?P<COMMA>,)|(?P<TRUE>⊤)|(?P<FALSE>⊥)"
    r"|(?P<ID>[^\W\d]\w*|\d+)", re.UNICODE
)


KEYWORDS = {"and": "AND", "or": "OR", "not": "NOT",
            "true": "TRUE", "false": "FALSE"}


def tokenize(text: str) -> list[Token]:
    tokens = []
    position = 0
    while position < len(text):
        match = TOKEN_PATTERN.match(text, position)
        if match is None:
            raise syntax_error(text, position, "Nedozvoljen znak")
        kind, value = match.lastgroup, match.group()
        if kind not in ("SPACE", "COMMENT"):
            if kind == "ID":
                kind = KEYWORDS.get(value.lower(), "ID")
            tokens.append(Token(kind, value, position))
        position = match.end()
    tokens.append(Token("EOF", "", len(text)))
    return tokens
