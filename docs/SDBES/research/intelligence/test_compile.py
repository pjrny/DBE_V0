import copy, json, unittest
from pathlib import Path
from compile_intelligence import compile_pilot

class TestPilot(unittest.TestCase):
    def setUp(self):
        self.p = json.loads(Path(__file__).with_name("historical-pilot.json").read_text())
    def test_valid(self):
        r = compile_pilot(self.p)
        self.assertEqual(r["scientific_promotions"], 0)
        self.assertEqual(len(r["feedback"]), 5)
    def test_promotion(self):
        self.p["publish"] = True
        with self.assertRaises(ValueError): compile_pilot(self.p)
    def test_duplicates(self):
        d = self.p["sources"]["q1000"]["local_decisions"]
        d.append(copy.deepcopy(d[0]))
        with self.assertRaises(ValueError): compile_pilot(self.p)
    def test_pin(self):
        self.p["sources"]["pes"]["ref"]["commit"] = "unverified"
        with self.assertRaises(ValueError): compile_pilot(self.p)
    def test_count(self):
        self.p["sources"]["authentic_human"]["rows"] = 1
        with self.assertRaises(ValueError): compile_pilot(self.p)

if __name__ == "__main__":
    unittest.main()
