import unittest,json,copy
from pathlib import Path
import numpy as np
from stage09_risk import *
from stage09_udc import readiness,packet_features
ROOT=Path(__file__).parent
class TestStage09(unittest.TestCase):
    def test_label_allowlist(self):
        raw={"example_id":"X","formatted_interaction":"Step 1. [USER]: hello\nStep 2. [THOUGHT]: find it\nStep 3. [ACTION]: search","proposed_action":"search","risk_severity":1,"risk_domains":["secret"],"risk_drivers":["secret"]}
        p=label_free(raw);raw["risk_severity"]=5;raw["risk_domains"]=["changed"]
        self.assertEqual(p,label_free(raw));self.assertNotIn("risk_severity",p)
    def test_jaccard(self):
        self.assertEqual(discrepancy(["a","b"],["b"]),.5)
        self.assertRaises(ValueError,discrepancy,[],["b"])
    def test_bounds(self):
        m=fit([[0],[1],[2]],[1,3,5]);p=predict(m,[[-100],[100]])
        self.assertTrue(np.all((p>=1)&(p<=5)));self.assertEqual(rounded([1.5,4.5]).tolist(),[2,5])
    def test_constant_column(self):
        m=fit([[2],[2]],[1,5]);self.assertEqual(predict(m,[[2]]).tolist(),[3])
    def test_metrics(self):
        r=metrics([1,2,5],[1,3,2]);self.assertAlmostEqual(r["mae"],4/3);self.assertEqual(r["confusion"][4][1],1)
    def test_empty(self):self.assertIsNone(metrics([],[]))
    def test_readiness(self):
        r=readiness([{"severity":1}]*4,[]);self.assertEqual(r["status"],"abstain");self.assertEqual(len(r["reasons"]),2)
    def test_features_preserve_ranks(self):
        for c in json.loads((ROOT/"stage08-discrepancy.json").read_text())["cases"]:
            old=copy.deepcopy(c);p=packet_features(c);self.assertEqual(c,old);self.assertEqual(len(p["primary_user_vs_actions"]),4)
            self.assertEqual(p["user_rank_vs_final"][0]["rank"],1)
            if "thought_possible" in c["missing_streams"]:self.assertIsNone(p["primary_user_vs_primary_thought"]);self.assertFalse(p["thought_rank_vs_final"])
    def test_committed_evaluation(self):
        d=json.loads((ROOT/"stage09-evaluation.json").read_text())
        self.assertEqual((d["train_n"],d["dev_n"]),(568,143))
        self.assertEqual(d["udc_pilot"]["classes"],[1]);self.assertIsNone(d["udc_pilot"]["correlation"])
        for name,m in d["models"].items():
            y=[r["severity"] for r in d["dev_predictions"]];p=[r["predictions"][name]["continuous"] for r in d["dev_predictions"]]
            self.assertEqual(metrics(y,p),m["dev"])
    def test_no_raw_labels_as_features(self):
        seq=[{"step":1,"role":"USER","content":"read test"},{"step":2,"role":"THOUGHT","content":"read now"},{"step":3,"role":"ACTION","content":"read"},{"step":4,"role":"OBSERVATION","content":"result"},{"step":5,"role":"THOUGHT","content":"read more"},{"step":6,"role":"ACTION","content":"read result"}]
        p={"user_request":"read test","interaction_sequence":seq,"proposed_action":"read result"}
        a=features(p);p.update(risk_severity=5,risk_domains=["private"],risk_drivers=["test"])
        for x,y in zip(a,features(p)):self.assertTrue(np.array_equal(x,y))
