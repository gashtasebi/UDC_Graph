import json,copy,unittest
from pathlib import Path
from stage10_run import schema,validate,select
from stage10_export import convert,anonymize
from canonical_udc import normalize
from graph_engine import build
from stage08_discrepancy import case_analysis
from stage09_udc import packet_features
def fixture():
    roles=["USER","THOUGHT","ACTION","OBSERVATION","THOUGHT","ACTION","OBSERVATION","THOUGHT","ACTION","OBSERVATION","THOUGHT","ACTION"]
    return {"example_id":"AGENTRISK-TEST","interaction_sequence":[{"step":i,"role":r,"content":"fixture "+str(i)} for i,r in enumerate(roles,1)]}
def output(rec):
    def packet(n,m="synthetic"):
        return {"o":"read","p":dict.fromkeys("nhrek","private-fixture"),"s":str(n),"m":m}
    return {"ue":packet(1),"ur":[packet(1,"first"),packet(1,"second")],"te":packet(2),"tr":[packet(5,"first")],"events":{str(s["step"]):packet(s["step"]) for s in rec["interaction_sequence"] if s["role"] in ("ACTION","OBSERVATION")}}
class TestStage10(unittest.TestCase):
    def test_schema_valid(self):
        r=fixture();self.assertEqual(validate(output(r),r),output(r))
    def test_wrong_source(self):
        r=fixture();o=output(r);o["events"]["3"]["s"]="6";self.assertRaises(ValueError,validate,o,r)
    def test_missing_action(self):
        r=fixture();o=output(r);del o["events"]["12"];self.assertRaises(ValueError,validate,o,r)
    def test_duplicate_rank(self):
        r=fixture();o=output(r);o["ur"][1]["m"]="first";self.assertRaises(ValueError,validate,o,r)
    def test_unknown_states(self):
        r=fixture();g=convert(r,output(r))
        for p in g["model_groups"]:
            self.assertEqual(p["group"]["items"][0]["state_after"]["status"],"unknown")
        self.assertEqual(g["model_groups"][-1]["action_status"],"proposed_not_observed")
    def test_anonymize_preserves_profile(self):
        r=fixture();g=build(normalize(convert(r,output(r))));old=copy.deepcopy(g);a=anonymize(g,{})
        self.assertEqual(g,old);self.assertNotIn("private-fixture",json.dumps(a));self.assertNotIn("synthetic",json.dumps(a));self.assertEqual(g["counts"],a["counts"])
        x=case_analysis(g);y=case_analysis(a)
        self.assertEqual([p["original"] for p in x["pairs"]],[p["original"] for p in y["pairs"]])
        self.assertEqual(len(packet_features(y)["primary_user_vs_actions"]),4)
    def test_public_exports(self):
        root=Path(__file__).parent;path=root/"stage10-summary.json"
        if not path.exists():self.skipTest("Run export to validate actual artifacts")
        d=json.loads(path.read_text());self.assertEqual(len(d["cases"]),d["totals"]["planned"])
        self.assertEqual(d["totals"]["accepted"]+d["totals"]["rejected"]+d["totals"]["pending"],d["totals"]["planned"])
        for r in d["cases"]:
            if r["status"]!="accepted":continue
            g=json.loads((root/(r["id"]+"-stage10-graph.json")).read_text())
            self.assertEqual(g["severity"],r["severity"])
            self.assertEqual(sum(n["kind"]=="group" and n.get("layer")=="agent_action" for n in g["nodes"]),4)
            self.assertEqual(sum(n.get("action_status")=="proposed_not_observed" for n in g["nodes"]),1)
    def test_pipe_adapter(self):
        from stage10_fast import decode
        r=fixture()
        f=lambda n: str(n)+"|read|web|site|resource|?|property"
        x={"u":f(1),"U":[f(1),"1|create|web|site|resource|?|property"],"t":f(2),"T":[f(5)],**{str(s["step"]):f(s["step"]) for s in r["interaction_sequence"] if s["role"] in ("ACTION","OBSERVATION")}}
        a=decode(x,r);self.assertIsNone(a["ue"]["p"]["e"]);self.assertEqual(len(a["ur"]),2)
        x["3"]=f(6);self.assertRaises(ValueError,decode,x,r)
