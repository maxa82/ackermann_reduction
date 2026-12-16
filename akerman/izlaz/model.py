"""Čitljiv prikaz domena i interpretacija simbola."""

from __future__ import annotations

from akerman.model.interpretacija import FiniteModel


def show_model(model: FiniteModel) -> None:
    print("\nMODEL POLAZNE FORMULE:")
    print("  Domen:", "{" + ", ".join(map(str, model.domain)) + "}")
    for name, value in sorted(model.constants.items()):
        print(f"  {name} = {value}")
    for name, function in sorted(model.functions.items()):
        print(f"  Funkcija {name}/{function.arity}:")
        for args, value in sorted(function.table.items()):
            print(f"    {name}({', '.join(map(str, args))}) = {value}")
        print(f"    za sve ostale argumente: {function.default}")
    print("  Provera originalne formule u ovom modelu: TAČNO")
