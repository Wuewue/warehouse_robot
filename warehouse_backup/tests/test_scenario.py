import json
import unittest

from core.scenario import DEMO, parse_scenario


class InputTests(unittest.TestCase):
    def test_invalid_inputs(self):
        edits = [
            lambda d: d["grid"].append("..."),
            lambda d: d.update(depot=[0, 2]),
            lambda d: d["tasks"][0].update(pickup=[1, 1]),
            lambda d: d["tasks"][0].update(after=["missing"]),
            lambda d: d["tasks"][1].update(id="A"),
            lambda d: d["tasks"][1].update(eligible_robots=["R9"]),
            lambda d: d["tasks"][1].update(duration=99),
            lambda d: d["robots"][0].update(available_slots=[99]),
            lambda d: d["slots"][0].update(duration=0),
        ]
        for index, edit in enumerate(edits):
            with self.subTest(case=index):
                data = json.loads(DEMO.read_text(encoding="utf-8-sig"))
                edit(data)
                with self.assertRaises(ValueError):
                    parse_scenario(data)
