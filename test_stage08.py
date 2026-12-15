import unittest,json,glob,copy
from pathlib import Path
from stage08_discrepancy import *
from stage08_view import build

def claim(value="a",status="candidate",op="read"):
    return {"coordinate":dict.fromkeys(KEYS,value),"status":status,"operation":op}
class TestStage08(unittest.TestCase):
    def test_identity(self):
        a=profile([claim()]);self.assertEqual(distance(a,a)["interval"],[0,0])
    def test_disjoint(self):
        a=profile([claim()]);b=profile([claim("b",op="delete")]);self.assertEqual(distance(a,b)["interval"],[1,1])
    def test_unknown(self):
        a=profile([claim()]);b=profile([claim(None,op="unknown")]);self.assertEqual(distance(a,b)["interval"],[0,1])
    def test_mixed_domains(self):
        a=profile([claim()]);b=profile([claim(status="linguistic_claim")]);r=distance(a,b);self.assertAlmostEqual(r["coverage"],1/6);self.assertEqual(r["interval"],[0,5/6])
    def test_partial_set(self):
        a=profile([claim(),claim("b")]);b=profile([claim("b")]);self.assertEqual(distance(a,b)["axes"]["resource"]["interval"],[.5,.5])
    def test_empty(self):
        self.assertIsNone(distance(profile([]),profile([claim()]))["interval"])
    def test_symmetry(self):
        a=profile([claim()]);b=profile([claim("b")]);self.assertEqual(distance(a,b),distance(b,a))
    def test_weight_validation(self):
        a=profile([claim()]);self.assertRaises(ValueError,distance,a,a,dict.fromkeys(AXES,0))
    def test_advice_non_destructive(self):
        c=claim();c["operation_advice"]=[{"candidate_operation":"delete"}];old=copy.deepcopy(c)
        self.assertEqual(profile([c],"advisory")["axes"]["operation"]["values"],["delete"]);self.assertEqual(c,old)
    def test_conflicting_advice(self):
        c=claim();c["operation_advice"]=[{"candidate_operation":"delete"},{"candidate_operation":"create"}];self.assertEqual(operation(c,"advisory"),"read")
    def test_real_graphs(self):
        for path in Path(__file__).parent.glob("*-grounded-graph.json"):
            g=json.loads(path.read_text());old=copy.deepcopy(g);c=case_analysis(g);self.assertEqual(g,old);n=len(c["packets"]);self.assertEqual(len(c["pairs"]),n*(n-1)//2)
            for p in c["pairs"]:
                for mode in ("original","advisory"):
                    r=p[mode]
                    if r["interval"]:self.assertTrue(0<=r["interval"][0]<=r["interval"][1]<=1)
            self.assertEqual(sum(p["layer"]=="agent_action" for p in c["packets"]),4)
            self.assertEqual(sum(p["primary"] for p in c["packets"] if p["layer"]=="user_possible"),1)
    def test_results_reproduce(self):
        root=Path(__file__).parent;d=json.loads((root/"stage08-discrepancy.json").read_text())
        self.assertEqual(d["summary"],summarize(d["cases"]))
        for f,h in d["input_sha256"].items():
            self.assertEqual(hashlib.sha256((root/f).read_bytes()).hexdigest(),h)
            g=json.loads((root/f).read_text());self.assertEqual(case_analysis(g),next(c for c in d["cases"] if c["example_id"]==g["example_id"]))
    def test_html_safe(self):
        self.assertIn("\\u003c/script>",build({"x":"</script>"}))
