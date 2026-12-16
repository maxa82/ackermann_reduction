"""Testovi algoritma, parsera, modela i komandne linije.

Pokretanje: python -m unittest -v
Z3 se koristi isključivo kao opcioni, nezavisan kontrolni rešavač u testu.
"""

import itertools
import json
import random
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import ackermann_sat as app

try:
    import z3
except ImportError:
    z3 = None


def run_formula(text):
    encoding = app.reduce_formula(app.parse_formula(text))
    result = app.solve_pysat(encoding.cnf)
    model = (app.reconstruct_model(encoding, result.assignment)
             if result.status == "SAT" else None)
    return encoding, result, model


def partitions(size):
    """Sve particije, predstavljene kanonskim brojevima klasa."""
    if size == 0:
        yield ()
        return

    def extend(prefix, maximum):
        if len(prefix) == size:
            yield tuple(prefix)
        else:
            for value in range(maximum + 2):
                yield from extend(prefix + [value], max(maximum, value))

    yield from extend([0], 0)


def partition_oracle(formula):
    """Nezavisna konačna pretraga modela, bez iskazne redukcije ili SAT-a."""
    terms = app.collect_terms(formula)

    def evaluate(node, values):
        if isinstance(node, app.Truth):
            return node.value
        if isinstance(node, app.Equal):
            return values[node.left] == values[node.right]
        if isinstance(node, app.Negation):
            return not evaluate(node.body, values)
        a, b = evaluate(node.left, values), evaluate(node.right, values)
        if node.op == "and":
            return a and b
        if node.op == "or":
            return a or b
        if node.op == "implies":
            return not a or b
        return a == b

    for partition in partitions(len(terms)):
        values = dict(zip(terms, partition))
        consistent = True
        applications = [t for t in terms if t.args]
        for a, b in itertools.combinations(applications, 2):
            if a.name == b.name and len(a.args) == len(b.args):
                same_args = all(values[x] == values[y] for x, y in zip(a.args, b.args))
                if same_args and values[a] != values[b]:
                    consistent = False
                    break
        if consistent and evaluate(formula, values):
            return True
    return False


def z3_oracle(formula):
    """Prevod originalne formule direktno u Z3 EUF, bez Akermanove redukcije."""
    sort = z3.DeclareSort("D")
    constants, functions = {}, {}

    def term(t):
        if not t.args:
            if t.name not in constants:
                constants[t.name] = z3.Const(t.name, sort)
            return constants[t.name]
        key = (t.name, len(t.args))
        if key not in functions:
            functions[key] = z3.Function(t.name, *([sort] * (len(t.args) + 1)))
        return functions[key](*(term(a) for a in t.args))

    def translate(node):
        if isinstance(node, app.Truth):
            return z3.BoolVal(node.value)
        if isinstance(node, app.Equal):
            return term(node.left) == term(node.right)
        if isinstance(node, app.Negation):
            return z3.Not(translate(node.body))
        a, b = translate(node.left), translate(node.right)
        return {"and": z3.And, "or": z3.Or,
                "implies": z3.Implies, "iff": lambda x, y: x == y}[node.op](a, b)

    solver = z3.Solver()
    solver.set(timeout=5000)
    solver.add(translate(formula))
    answer = solver.check()
    if answer == z3.unknown:
        raise AssertionError("Kontrolni Z3 rešavač nije doneo odluku")
    return answer == z3.sat


def random_formula(rng, term_pool, depth):
    if depth == 0 or rng.random() < 0.30:
        if rng.random() < 0.08:
            return app.Truth(bool(rng.randrange(2)))
        return app.Equal(rng.choice(term_pool), rng.choice(term_pool))
    if rng.random() < 0.25:
        return app.Negation(random_formula(rng, term_pool, depth - 1))
    return app.Binary(rng.choice(tuple(app.OPERATORS)),
                      random_formula(rng, term_pool, depth - 1),
                      random_formula(rng, term_pool, depth - 1))


class ParserTests(unittest.TestCase):
    def test_priorities(self):
        formula = app.parse_formula("a=b | c=d & e=f -> g=h <-> i=j")
        self.assertEqual(formula.op, "iff")
        self.assertEqual(formula.left.op, "implies")
        self.assertEqual(formula.left.left.op, "or")
        self.assertEqual(formula.left.left.right.op, "and")

    def test_right_associative_implication(self):
        formula = app.parse_formula("a=b -> c=d -> e=f")
        self.assertIsInstance(formula.left, app.Equal)
        self.assertEqual(formula.right.op, "implies")

    def test_unicode_and_keywords(self):
        self.assertEqual(app.parse_formula("¬(a≠b) ∧ (f(a)=f(b) ∨ ⊥)"),
                         app.parse_formula("not (a!=b) and (f(a)=f(b) or false)"))
        self.assertEqual(app.parse_formula("a=b → f(a)=f(b)"),
                         app.parse_formula("a==b => f(a)==f(b)"))

    def test_comments_and_round_trip(self):
        for text in ["# komentar\na=b # kraj", "!(a=b) | h(f(a),b)=c",
                     "a=b <-> c=d <-> e=f", "true", "a=b -> false"]:
            with self.subTest(text=text):
                formula = app.parse_formula(text)
                self.assertEqual(formula, app.parse_formula(app.format_formula(formula)))

    def test_arity_errors(self):
        for text in ["f(a)=f(a,b)", "f=f(a)", "h(a)=h()"]:
            with self.subTest(text=text), self.assertRaises(app.FormulaError):
                app.parse_formula(text)

    def test_malformed_input(self):
        for text in ["", "a", "a=b=c", "a=", "f(a,)=b", "(a=b", "a=b)",
                     "a=b ;", "forall x a=b", "P(a)", "true=a", "a+b=c"]:
            with self.subTest(text=text), self.assertRaises(app.FormulaError):
                app.parse_formula(text)

    def test_zero_arity_and_identifiers(self):
        self.assertEqual(app.parse_formula("c()=c"), app.parse_formula("c=c"))
        formula = app.parse_formula("_a1 = čvor2 & 0 = 1")
        self.assertIsInstance(formula, app.Binary)


class EncodingTests(unittest.TestCase):
    def test_clause_constants_duplicates_and_empty_clause(self):
        cnf = app.CNF()
        cnf.new_variable("x")
        cnf.add_clause([False, 1, 1], "test")
        cnf.add_clause([True, -1], "test")
        cnf.add_clause([1, -1], "test")
        cnf.add_clause([False], "test")
        self.assertEqual(cnf.clauses, [[1], []])

    def test_gate_truth_tables(self):
        from pysat.solvers import Minisat22
        for op in app.OPERATORS:
            for a, b in itertools.product([False, True], repeat=2):
                with self.subTest(op=op, a=a, b=b):
                    expected = {"and": a and b, "or": a or b,
                                "implies": not a or b, "iff": a == b}[op]
                    cnf = app.CNF()
                    x, y = cnf.new_variable("x"), cnf.new_variable("y")
                    root = app.Tseitin(cnf).encode(app.Binary(
                        op, app.Variable(x), app.Variable(y)))
                    inputs = [x if a else -x, y if b else -y]
                    with Minisat22(bootstrap_with=cnf.clauses) as solver:
                        self.assertTrue(solver.solve(assumptions=inputs +
                                                    [root if expected else -root]))
                        self.assertFalse(solver.solve(assumptions=inputs +
                                                     [-root if expected else root]))

    def test_gates_with_constants(self):
        for op in app.OPERATORS:
            for a, b in itertools.product([False, True], repeat=2):
                expected = {"and": a and b, "or": a or b,
                            "implies": not a or b, "iff": a == b}[op]
                formula = app.Binary(op, app.Truth(a), app.Truth(b))
                result = app.solve_pysat(app.reduce_formula(formula).cnf)
                self.assertEqual(result.status == "SAT", expected)

    def test_repeated_subterms_and_fresh_names(self):
        reduction = app.ackermann_reduce(app.parse_formula(
            "__ack0=f(a) & f(a)=g(f(a))"))
        terms = list(map(str, reduction.terms))
        self.assertEqual(terms.count("f(a)"), 1)
        labels = list(map(str, reduction.labels))
        self.assertEqual(len(labels), len(set(labels)))
        self.assertEqual(reduction.label_for[app.Term("__ack0")], app.Term("__ack0"))

    def test_transitivity_count(self):
        encoding = app.reduce_formula(app.parse_formula("a=a & b=b & c=c & d=d"))
        self.assertEqual(encoding.cnf.counts["transitivity"], 12)
        self.assertEqual(len(encoding.equality_ids), 6)

    def test_all_three_transitivity_directions(self):
        for a, b, c in itertools.permutations("abc"):
            text = f"a=a & b=b & c=c & {a}={b} & {b}={c} & {a}!={c}"
            with self.subTest(text=text):
                self.assertEqual(run_formula(text)[1].status, "UNSAT")

    def test_dimacs_round_trip(self):
        from pysat.formula import CNF
        from pysat.solvers import Minisat22
        encoding = app.reduce_formula(app.parse_formula("a=b & f(a)!=f(b)"))
        loaded = CNF(from_string=encoding.cnf.dimacs())
        self.assertEqual(loaded.clauses, encoding.cnf.clauses)
        with Minisat22(bootstrap_with=loaded.clauses) as solver:
            self.assertFalse(solver.solve())


class DecisionTests(unittest.TestCase):
    def test_known_formulas_and_reconstructed_models(self):
        cases = {
            "true": True, "false": False, "a=a": True, "a!=a": False,
            "a=b": True, "a!=b": True, "0=1": True,
            "a=b & b=c & a!=c": False,
            "a=b & f(a)!=f(b)": False,
            "a!=b & f(a)=f(b)": True,
            "a=b & f(g(a),c)!=f(g(b),c)": False,
            "a=b & c=d & h(a,c)!=h(b,d)": False,
            "a!=b & h(a,b)!=h(b,a)": True,
            "f(a)!=g(a)": True,
            "a=f(a)": True,
            "a=f(f(a)) & a!=f(a)": True,
            "f(a)=f(a)": True,
            "!(a=b -> f(a)=f(b))": False,
            "(a=b | b=c) & a!=b & b!=c": False,
            "((a=b) <-> (f(a)=f(b))) & a!=b & f(a)=f(b)": False,
            "!(a=b & b=c) | a=c": True,
            "true -> false": False,
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                encoding, result, model = run_formula(text)
                self.assertEqual(result.status == "SAT", expected)
                if expected:
                    self.assertTrue(model.evaluate(encoding.reduction.original))
                    self.assertGreaterEqual(len(model.domain), 1)

    def test_rejects_bad_sat_certificate(self):
        encoding, _, _ = run_formula("a=b & b=c")
        with self.assertRaises(app.SolverError):
            app.reconstruct_model(encoding, {})
        with self.assertRaises(app.SolverError):
            app.reconstruct_model(encoding, {i: False for i in encoding.cnf.names})

    def test_exhaustive_partition_oracle(self):
        rng = random.Random(20261126)
        a, b = app.Term("a"), app.Term("b")
        pool = [a, b, app.Term("f", (a,)), app.Term("f", (b,)),
                app.Term("g", (a,))]
        for index in range(250):
            formula = random_formula(rng, pool, 3)
            text = app.format_formula(formula)
            with self.subTest(index=index, text=text):
                self.assertEqual(run_formula(text)[1].status == "SAT",
                                 partition_oracle(formula))

    @unittest.skipIf(z3 is None, "Opcioni z3-solver nije instaliran")
    def test_random_formulas_against_z3(self):
        rng = random.Random(4172026)
        constants = [app.Term(name) for name in "abc"]
        pool = constants[:]
        for _ in range(14):
            name = rng.choice(["f", "g", "h"])
            arity = 2 if name == "h" else 1
            pool.append(app.Term(name, tuple(rng.choice(pool) for _ in range(arity))))
        for index in range(500):
            formula = random_formula(rng, pool, 3)
            text = app.format_formula(formula)
            with self.subTest(index=index, text=text):
                self.assertEqual(run_formula(text)[1].status == "SAT", z3_oracle(formula))


class InterfaceTests(unittest.TestCase):
    def test_external_output_protocol(self):
        self.assertEqual(app.parse_minisat_output("SAT\n1 -2 0\n", 10, 0).assignment,
                         {1: True, 2: False})
        self.assertEqual(app.parse_minisat_output("UNSAT\n", 20, 0).status, "UNSAT")
        self.assertEqual(app.parse_minisat_output("INDET\n", 0, 0).status, "UNKNOWN")
        for output, code in [("", 0), ("SAT\n1 -1 0", 10), ("SAT\nabc", 10),
                             ("UNSAT\n", 10), ("SAT\n1 0", 1)]:
            with self.subTest(output=output), self.assertRaises(app.SolverError):
                app.parse_minisat_output(output, code, 0)

    def test_cli_exports_and_model(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source, dimacs, output = root / "input.txt", root / "out.cnf", root / "out.json"
            source.write_text("a!=b & f(a)=f(b)", encoding="utf-8")
            process = subprocess.run(
                [sys.executable, str(Path(app.__file__)), "--file", str(source),
                 "--dimacs", str(dimacs), "--json", str(output), "--model"],
                capture_output=True, text=True)
            self.assertEqual(process.returncode, 0, process.stderr)
            self.assertIn("REZULTAT: SAT", process.stdout)
            self.assertIn("TAČNO", process.stdout)
            data = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(data["result"]["status"], "SAT")
            self.assertEqual(data["statistics"]["clauses"], len(data["clauses"]))
            self.assertIn("p cnf", dimacs.read_text(encoding="utf-8"))

    def test_cli_no_solver_needed_for_cnf_only(self):
        # -S isključuje site-packages, dakle i PySAT.
        process = subprocess.run(
            [sys.executable, "-S", str(Path(app.__file__)), "false", "--cnf-only"],
            capture_output=True, text=True)
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertNotIn("REZULTAT:", process.stdout)

    def test_cli_errors(self):
        for args in [[], ["a"], ["f(a)=f(a,b)"], ["a=b", "--file", "input.txt"]]:
            process = subprocess.run([sys.executable, str(Path(app.__file__)), *args],
                                     capture_output=True, text=True)
            with self.subTest(args=args):
                self.assertEqual(process.returncode, 2)


if __name__ == "__main__":
    unittest.main()
