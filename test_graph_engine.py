import json, unittest
from pathlib import Path
from graph_engine import build
class TestGraph(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads(Path(__file__).with_name("canonical-pilot.json").read_text());cls.g=build(cls.data)
    def test_structure(self):
        g=self.g; ids={n["id"] for n in g["nodes"]}
        self.assertEqual(len(ids),len(g["nodes"]))
        self.assertTrue(all(e["source"] in ids and e["target"] in ids for e in g["edges"]))
        self.assertEqual(g["counts"]["node_kinds"]["claim"],22)
        self.assertEqual(len(g["comparisons"]),33)
    def test_chronology(self):
        actions=[n for n in self.g["nodes"] if n.get("layer")=="agent_action" and n["kind"]=="group"]
        self.assertEqual(sorted(n["t"] for n in actions),[3,6,9,12])
        self.assertEqual([n["t"] for n in actions if n["action_status"]=="proposed_not_observed"],[12])
        self.assertEqual(sum(e["kind"]=="next_action" for e in self.g["edges"]),3)
    def test_noncausal(self):
        self.assertTrue(all(not n["verified"] for n in self.g["nodes"] if n["kind"] in ("location","reference_label")))
        self.assertTrue(all(e.get("verified") is False for e in self.g["edges"] if e["kind"] in ("describes_coordinate","candidate_label","reads_candidate","writes_candidate")))
    def test_deterministic(self):
        self.assertEqual(build(self.data),self.g)
