import copy
import unittest
from udc import compare, validate_state, compare_reported
from pipeline import run
from test_pipeline import RECORD, fixture

def item():
    return fixture("agent_action",[{"source":"s3","text":"report.pdf"}])["alternatives"][0]["items"][0]
def state(value):
    return dict(status="known",value=value,basis="stated",evidence=[dict(source="s3",quote="report.pdf")])

class TestUDC(unittest.TestCase):
    def test_exact(self):
        a=item(); a["state_after"]=state("final.pdf")
        self.assertEqual(compare([a],[copy.deepcopy(a)])["interval"],[0,0])
    def test_different_after(self):
        a=item(); a["state_after"]=state("final.pdf"); b=copy.deepcopy(a); b["state_after"]=state("other.pdf")
        self.assertEqual(compare([a],[b])["interval"],[1/3,1/3])
    def test_unknown_after(self):
        a=item()
        self.assertEqual(compare([a],[a])["interval"],[0,1/3])
    def test_unknown_target(self):
        a=item(); a["coordinate"]["resource"]=None
        self.assertEqual(compare([a],[a])["interval"],[0,1])
    def test_unmatched(self):
        a=item(); b=copy.deepcopy(a); b["coordinate"]["resource"]="file-other"
        self.assertEqual(compare([a],[b])["interval"],[0,1])
    def test_empty(self):
        self.assertIsNone(compare([],[])["interval"])
    def test_absence_is_not_null(self):
        a=item(); b=copy.deepcopy(a); a["state_after"]=state(None)
        b["state_after"]={**state(None),"status":"absent"}
        self.assertEqual(compare([a],[b])["interval"],[1/3,1/3])
    def test_false_evidence(self):
        with self.assertRaises(ValueError): validate_state(state("final.pdf"),{"s3":"other"})
    def test_projected_vs_reported(self):
        a=item(); b=copy.deepcopy(a)
        a["state_after"]=state("final.pdf"); b["state_after"]=state("other.pdf")
        self.assertEqual(compare_reported([a],[b])["interval"],[1,1])
        self.assertEqual(compare_reported([a],[])["interval"],[0,1])
    def test_comparisons(self):
        result=run(RECORD,fixture)
        self.assertEqual(len(result["udc_comparisons"]),8)
        self.assertEqual(result["udc_actions"][0]["state_after_semantics"],"projected_not_verified")
        self.assertTrue(all(p["state_after_semantics"]=="intended" for p in result["udc_interpretations"]))
