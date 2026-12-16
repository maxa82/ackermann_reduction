"""Čvorovi sintaksnog stabla i oznake binarnih veznika."""

from __future__ import annotations

from dataclasses import dataclass

from akerman.jezik.termi import Term


@dataclass(frozen=True)
class Truth:
    value: bool


@dataclass(frozen=True)
class Equal:
    left: Term
    right: Term


@dataclass(frozen=True)
class Variable:
    number: int


@dataclass(frozen=True)
class Negation:
    body: Formula


@dataclass(frozen=True)
class Binary:
    op: str
    left: Formula
    right: Formula


Formula = Truth | Equal | Variable | Negation | Binary


OPERATORS = {"and": "&", "or": "|", "implies": "->", "iff": "<->"}
