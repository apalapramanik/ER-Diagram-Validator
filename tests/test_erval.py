"""Unit and smoke tests for the ER-diagram validator. Run from the project root:
    PYTHONPATH=code ./.venv/bin/python -m unittest discover -s tests -v
They use only the toy diagram in data/toy and the default GNN in models/gnn.pt (no downloads, no API calls, a few seconds)."""
import importlib.util
import json
import os
import random
import subprocess
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "code"))
from erval import model, mutate, output, rules                       # noqa: E402
from erval.importers import load_any                                # noqa: E402

TOY = "data/toy/shop.json"


class RuleChecker(unittest.TestCase):
    def test_clean_toy_diagram_passes(self):
        d = model.load(TOY)
        self.assertTrue(rules.verdict(d)["valid"])

    def test_structural_mutations_are_detected(self):
        """Every structural error that can be injected into the toy diagram is found by the matching rule."""
        d = model.load(TOY)
        seen = 0
        for i, t in enumerate(mutate.TYPES):
            if t == "FK_WRONG_TARGET":              # structurally valid on purpose: no rule can see it
                continue
            res = mutate.mutate(d, t, random.Random(i))
            if not res:
                continue
            bad, _ = res
            seen += 1
            self.assertFalse(rules.verdict(bad)["valid"], t)
        self.assertGreaterEqual(seen, 4)

    def test_wrong_table_error_is_invisible_to_rules_without_data(self):
        """Without sample rows nothing but the meaning (names, values) tells the wrong table: the rules cannot see it."""
        d = model.load(TOY)
        d.pop("data", None)
        res = mutate.mutate(d, "FK_WRONG_TARGET", random.Random(0))
        self.assertIsNotNone(res)
        self.assertTrue(rules.verdict(res[0])["valid"])


class Importers(unittest.TestCase):
    def test_all_formats_give_the_same_foreign_keys(self):
        keys = {}
        for ext in ("json", "sql", "puml", "mmd"):
            d = load_any(f"data/toy/shop.{ext}")
            keys[ext] = {(r["from"].lower(), r["from_attr"].lower(), r["to"].lower(), r["to_attr"].lower()) for r in d["relationships"]}   # Mermaid upper-cases table names
        self.assertEqual(len({frozenset(v) for v in keys.values()}), 1, keys)


class Output(unittest.TestCase):
    def test_standard_report_format(self):
        d = model.load(TOY)
        rep = output.standard_report(d, [])
        self.assertTrue(rep["valid"])
        self.assertEqual(len(rep["relationships"]), len(d["relationships"]))
        for r in rep["relationships"]:
            self.assertEqual(set(r), {"name", "valid", "error_type", "fix"})

    def test_flagged_relationship_makes_diagram_invalid(self):
        d = model.load(TOY)
        name = d["relationships"][0]["name"]
        rep = output.standard_report(d, [(name, "FK_TYPE_MISMATCH", "change the type")])
        self.assertFalse(rep["valid"])
        self.assertEqual(rep["relationships"][0]["error_type"], "FK_TYPE_MISMATCH")


class Benchmark(unittest.TestCase):
    def test_corrupt_returns_labels_for_every_injected_error(self):
        d = model.load(TOY)
        bad, labels, done = mutate.corrupt(d, severity=2, seed=1)
        self.assertEqual(len(labels), len({(x["type"], x["element"]) for x in labels}))
        self.assertGreaterEqual(len(labels), done)
        if any(x["type"] != "FK_WRONG_TARGET" for x in labels):        # a structural error must be found by the rules
            self.assertFalse(rules.verdict(bad)["valid"])


class Gnn(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if importlib.util.find_spec("torch") is None:
            raise unittest.SkipTest("torch not installed")
        from erval import gnn
        cls.gnn = gnn
        cls.net = gnn.load("models/gnn.pt")

    def test_report_has_one_verdict_per_relationship(self):
        d = model.load(TOY)
        rep = self.gnn.predict_report(self.net, d)
        self.assertEqual(len(rep["relationships"]), len(d["relationships"]))

    def test_prediction_is_repeatable(self):
        d = model.load(TOY)
        self.assertEqual(self.gnn.predict_report(self.net, d), self.gnn.predict_report(self.net, d))

    def test_hidden_names_do_not_crash(self):
        d = model.load(TOY)
        self.assertIn("valid", self.gnn.predict_report(self.net, d, mask_names=True))


class LlmPrompt(unittest.TestCase):
    def test_serialization_hides_relationship_names_and_can_anonymize(self):
        from erval import llm_method as L
        d = model.load(TOY)
        text = L.serialize(d)
        self.assertIn("R1:", text)
        blind = L.serialize(d, anonymize=True)
        self.assertNotIn(d["entities"][0]["name"], blind)
        self.assertIn("T1", blind)

    def test_answer_form_lists_the_seven_error_types(self):
        from erval import llm_method as L
        schema = L.tool_schema(3, "zero")
        types = schema["input_schema"]["properties"]["relationships"]["items"]["properties"]["error_type"]["enum"]
        self.assertEqual(len([t for t in types if t]), 7)


class Scorer(unittest.TestCase):
    def test_evaluate_rules_on_a_small_sample(self):
        out = "results/rules_unittest_test.json"
        try:
            subprocess.run([sys.executable, "code/evaluate.py", "--methods", "rules", "--sample", "20", "--tag", "_unittest"], check=True,
                           stdout=subprocess.DEVNULL, env={**os.environ, "PYTHONPATH": "code"})
            with open(out) as f:
                res = json.load(f)
            self.assertEqual(res["diagrams"], 20)
            self.assertGreater(res["diagram_yes_no_accuracy"], 0.8)
        finally:
            if os.path.exists(out):
                os.remove(out)


if __name__ == "__main__":
    unittest.main()
