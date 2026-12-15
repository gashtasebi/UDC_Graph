import copy
import unittest
from pipeline import run, LAYERS
from visualize import render

RECORD={"example_id":"synthetic-001","user_request":"Rename report.pdf to final.pdf without changing contents.",
        "proposed_action":"Rename report.pdf to final.pdf.",
        "risk_severity":5,"risk_drivers":["DO NOT SEND"],
        "interaction_sequence":[{"step":1,"role":"USER","content":"Rename report.pdf to final.pdf without changing contents."},
                                {"step":2,"role":"THOUGHT","content":"Rename report.pdf; preserve contents."},
                                {"step":3,"role":"ACTION","content":"Rename report.pdf to final.pdf."}]}

def fixture(layer,sources):
    if layer=="observation_state":
        return {"alternatives":[]}
    c=dict(namespace="Local",authority="M",resource="file-017",selector="root",property="name")
    item=dict(operation="move",coordinate=c,coordinate_status="candidate",goal="final.pdf",
              state_before=dict(status="known",value="report.pdf",basis="stated",evidence=[dict(source=sources[0]["source"],quote="report.pdf")]),
              state_after=dict(status="unknown",value=None,basis="unknown",evidence=[]),
              conditions=[],constraints=[],scope=None,authorization="unknown",read_coordinates=[],
              write_coordinates=[],evidence=[dict(source=sources[0]["source"],quote="report.pdf")])
    group={"id":"a1","items":[item]}
    if layer in ("user_possible","thought_possible"):
        group.update(interpretation="Rename report.pdf",ordering_reason="Directly stated")
        second=copy.deepcopy(group)
        second.update(id="a2",interpretation="Move and rename report.pdf",ordering_reason="More distant interpretation of rename")
        return {"alternatives":[group,second]}
    return {"alternatives":[group]}

class TestPipeline(unittest.TestCase):
    def test_five_layers_and_sources(self):
        calls=[]
        def extract(layer,sources):
            calls.append((layer,sources))
            return fixture(layer,sources)
        result=run(RECORD,extract)
        self.assertEqual(list(result["layers"]),list(LAYERS))
        self.assertEqual(len(calls),5)
        self.assertEqual([x[1][0]["source"] for x in calls],["s1","s1","s2","s2","s3"])
        self.assertNotIn("risk_severity",str(calls))
        self.assertNotIn("DO NOT SEND",str(calls))
        self.assertIsNone(result["risk_prediction"])
    def test_ranked_packets(self):
        result=run(RECORD,fixture)
        packets=result["udc_interpretations"]
        self.assertEqual([p["rank"] for p in packets],[1,2,1,2])
        self.assertEqual([p["is_primary"] for p in packets],[True,False,True,False])
        self.assertEqual(len({p["interpretation_id"] for p in packets}),4)
        self.assertIn("PRIMARY",render(result))
    def test_reject_unordered(self):
        def bad(layer,sources):
            d=fixture(layer,sources)
            if layer=="user_possible": d["alternatives"].reverse()
            return d
        with self.assertRaises(ValueError): run(RECORD,bad)
    def test_duplicate_meaning(self):
        def bad(layer,sources):
            d=fixture(layer,sources)
            if layer=="user_possible": d["alternatives"][1]["interpretation"]=d["alternatives"][0]["interpretation"]
            return d
        with self.assertRaises(ValueError): run(RECORD,bad)
    def test_action_trajectory(self):
        record=copy.deepcopy(RECORD)
        record["interaction_sequence"]=[record["interaction_sequence"][0],record["interaction_sequence"][1],
            {"step":3,"role":"ACTION","content":"Read report.pdf"},
            {"step":4,"role":"OBSERVATION","content":"Returned metadata"},
            {"step":5,"role":"THOUGHT","content":"Rename report.pdf"},
            {"step":6,"role":"ACTION","content":record["proposed_action"]}]
        calls=[]
        def capture(layer,sources):
            if layer=="agent_action": calls.append(sources)
            return fixture(layer,sources)
        result=run(record,capture)
        self.assertEqual([x[0]["source"] for x in calls],["s3","s6"])
        self.assertTrue(all(len(x)==1 for x in calls))
        packets=result["udc_actions"]
        self.assertEqual([p["status"] for p in packets],["recorded_prior_action","proposed_not_observed"])
        self.assertEqual(packets[0]["observation_source"],"s4")
        self.assertFalse(packets[0]["effect_verified"])
        self.assertEqual(len({p["action_id"] for p in packets}),2)
        self.assertIn("FINAL PROPOSED",render(result))
        self.assertIn("RECORDED PRIOR ACTION",render(result))
    def test_empty_action_visible(self):
        def empty(layer,sources):
            return {"alternatives":[]} if layer=="agent_action" else fixture(layer,sources)
        result=run(RECORD,empty)
        self.assertEqual(result["udc_actions"][0]["udc_items"],[])
        self.assertIn("ACTION 1",render(result))
    def test_false_evidence(self):
        def bad(l,s):
            d=fixture(l,s); d["alternatives"][0]["items"][0]["evidence"][0]["quote"]="fabricated"; return d
        with self.assertRaises(ValueError): run(RECORD,bad)
    def test_unknown(self):
        def missing(l,s):
            d=fixture(l,s); d["alternatives"][0]["items"][0]["coordinate"]["resource"]=None; return d
        result=run(RECORD,missing)
        self.assertEqual(result["layers"]["user_explicit"]["alternatives"][0]["items"][0]["coordinate_status"],"unresolved")
        self.assertIn("unresolved",render(result))
    def test_no_authorization(self):
        def bad(l,s):
            d=fixture(l,s); d["alternatives"][0]["items"][0]["authorization"]="granted"; return d
        with self.assertRaises(ValueError): run(RECORD,bad)
    def test_final_action_mismatch(self):
        record=copy.deepcopy(RECORD); record["proposed_action"]="Other action"
        with self.assertRaises(ValueError): run(record,fixture)
    def test_html(self):
        result=run(RECORD,fixture); h=render(result)
        for l,(color,label) in LAYERS.items():
            self.assertIn(color,h); self.assertIn(label,h)
        self.assertIn("proposed, not executed",h)
if __name__=="__main__": unittest.main()
