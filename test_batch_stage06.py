import unittest,json,tempfile
from pathlib import Path
from batch_llm import grammar,adapt
from export_stage06 import export_case,batch_view
from pipeline import validate
from event_llm import convert, schema
class TestBatch(unittest.TestCase):
    def test_compact_adaptation(self):
        src=[{"source":"s1","text":"List files."}]
        p=dict(namespace=None,authority=None,resource="files",selector=None,property=None)
        unknown={"kind":"unknown","value":None,"basis":"unknown"}
        raw={"groups":[{"meaning":"list files","reason":"explicit","items":[{"op":"read","p":p,"goal":"list","before":unknown,"after":unknown,"c":[],"k":[],"scope":None,"r":[],"w":[],"source":"s1"}]}]}
        r=adapt(raw,"user_possible",src);validate(r,src,"user_possible")
        self.assertEqual(r["alternatives"][0]["items"][0]["evidence"][0]["quote"],"List files.")
        self.assertEqual(grammar("user_possible",src)["properties"]["groups"]["items"]["properties"]["items"]["maxItems"],2)
    def test_event_v2_reported_state(self):
        src={"source":"s7","text":"The task status is completed."}
        raw={"items":[{"p":{"n":"todolist","h":None,"r":"task","e":None,"k":"status"},"a":{"s":"known","v":"completed","b":"stated"}}]}
        result=convert(raw,"observation_state",src)
        validate(result,[src],"observation_state")
        it=result["alternatives"][0]["items"][0]
        self.assertEqual(it["operation"],"unknown");self.assertEqual(it["state_before"]["status"],"unknown")
        self.assertEqual(it["state_after"]["value"],"completed")
        self.assertEqual(schema("observation_state")["properties"]["items"]["maxItems"],2)
    def test_event_v2_action(self):
        src={"source":"s3","text":"List my tasks"}
        p={"n":"todolist","h":None,"r":"tasks","e":None,"k":"status"}
        u={"s":"unknown","v":None,"b":"unknown"}
        raw={"items":[{"op":"read","p":p,"g":"list tasks","b":u,"a":u,"c":[],"k":[],"scope":None,"r":[],"w":[]}]}
        r=convert(raw,"agent_action",src);validate(r,[src],"agent_action")
        self.assertEqual(r["alternatives"][0]["items"][0]["evidence"][0]["quote"],src["text"])
    def test_rejected_action_record_without_claim(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"case";(p/"logs").mkdir(parents=True)
            (p/"outcomes.json").write_text(json.dumps([{"layer":"agent_action","source_ids":["s3"],"status":"rejected"}]))
            g,s=export_case(p,Path(tmp)/"out")
            self.assertEqual(s["status"],"partial");self.assertEqual(s["items"],0);self.assertEqual(s["rejected_calls"],1)
            n=next(n for n in g["nodes"] if n["kind"]=="group")
            self.assertEqual(n["extraction_status"],"rejected");self.assertEqual(n["t"],3)
            self.assertEqual(n["action_status"],"recorded_action_status_unknown")
    def test_embedded_case_selector(self):
        base=Path(__file__).parent;g=json.loads((base/"graph-pilot.json").read_text())
        h=batch_view([g],(base/"explorer_template.html").read_text())
        self.assertIn("caseSelect",h);self.assertIn('id="collection"',h);self.assertIn("AGENTRISK-605",h)
