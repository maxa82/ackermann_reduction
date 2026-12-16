"""KNF: promenljive, klauze, brojači i zapis DIMACS."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import Iterable

from akerman.iskazna.literali import Literal


@dataclass
class CNF:
    names: dict[int, str] = field(default_factory=dict)
    clauses: list[list[int]] = field(default_factory=list)
    counts: Counter = field(default_factory=Counter)

    @property
    def nvars(self) -> int:
        return len(self.names)

    def new_variable(self, description: str) -> int:
        number = self.nvars + 1
        self.names[number] = description
        return number

    def add_clause(self, literals: Iterable[Literal], category: str) -> None:
        seen: set[int] = set()
        clause = []
        for literal in literals:
            if isinstance(literal, bool):
                if literal:
                    return  # Klauza sadrži true, pa je tautologija.
                continue
            if not isinstance(literal, int) or not 1 <= abs(literal) <= self.nvars:
                raise ValueError(f"Neispravan literal: {literal!r}")
            if -literal in seen:
                return
            if literal not in seen:
                seen.add(literal)
                clause.append(literal)
        self.clauses.append(clause)  # Prazna klauza predstavlja false.
        self.counts[category] += 1

    def dimacs(self) -> str:
        lines = ["c Akermanova redukcija bazne jednakosne formule"]
        lines += [f"c p{number}: {name}" for number, name in self.names.items()]
        lines.append(f"p cnf {self.nvars} {len(self.clauses)}")
        lines += [" ".join(map(str, clause + [0])) for clause in self.clauses]
        return "\n".join(lines) + "\n"
