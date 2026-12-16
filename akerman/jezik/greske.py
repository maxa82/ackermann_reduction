"""Sintaksna greška i njen položaj u ulaznom tekstu."""

from __future__ import annotations


class FormulaError(ValueError):
    pass


def syntax_error(text: str, position: int, message: str) -> FormulaError:
    line_number = text.count("\n", 0, position) + 1
    start = text.rfind("\n", 0, position) + 1
    end = text.find("\n", position)
    if end == -1:
        end = len(text)
    column = position - start + 1
    return FormulaError(f"{message} (red {line_number}, kolona {column})\n"
                        f"{text[start:end]}\n{' ' * (column - 1)}^")
