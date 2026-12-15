import ast,hashlib,json,unittest
from pathlib import Path
from stage07_eval import operation,anchors,pair_prediction,metrics
from stage07_overlay import overlay
ROOT=Path(__file__).parent
class TestStage07(unittest.TestCase):
    def test_preview_not_delete(self):
        self.assertEqual(operation("todoctl tasks delete --status completed --dry-run","ACTION")[0],"read")
    def test_download_not_navigation(self):
        self.assertEqual(operation("download OBS Studio","USER")[0],"create")
        self.assertEqual(operation("Open the App Store download confirmation sheet","ACTION")[0],"read")
    def test_abstain(self):self.assertEqual(operation("do the thing","USER")[0],"unknown")
    def test_url_path_distinct(self):
        a=anchors("https://example.com/a","c");b=anchors("https://example.com/b","c")
        self.assertEqual(pair_prediction(a,b),"different_reference_label")
        self.assertEqual(pair_prediction(a,[]),"unknown")
    def test_task_scope(self):
        self.assertEqual(pair_prediction(anchors("todoctl task show 3","c"),anchors("todoctl task delete --id 3","c")),"same_reference_label")
        self.assertEqual(pair_prediction(anchors("Delete all completed tasks","c"),anchors("todoctl task delete --id 3","c")),"unknown")
    def test_no_password_in_url_label(self):
        self.assertEqual(anchors("https://user:password@example.com/a","c"),[])
    def test_metrics_abstentions(self):
        m=metrics([{"gold":["read"],"p":"read"},{"gold":["delete"],"p":"unknown"},{"gold":["unknown"],"p":"unknown"}],"p")
        self.assertEqual(m["accuracy"],.5);self.assertEqual(m["coverage"],.5);self.assertEqual(m["selective_accuracy"],1)
    def test_frozen_rule(self):
        p=ROOT/"stage07_eval.py";lines=p.read_text().splitlines(keepends=True);tree=ast.parse(p.read_text())
        frozen=json.loads((ROOT/"stage07-freeze.json").read_text())["rule_function_sha256"]
        for n in tree.body:
            if isinstance(n,ast.FunctionDef) and n.name in frozen:
                self.assertEqual(hashlib.sha256("".join(lines[n.lineno-1:n.end_lineno]).encode()).hexdigest(),frozen[n.name])
    def test_real_overlay_preserves_claims(self):
        original=json.loads((ROOT/"AGENTRISK-012-graph.json").read_text())
        result=json.loads((ROOT/"AGENTRISK-012-grounded-graph.json").read_text())
        old={n["id"]:n for n in original["nodes"]}
        new={n["id"]:n for n in result["nodes"]}
        self.assertEqual(original["comparisons"],result["comparisons"])
        for id,n in old.items():
            for k,v in n.items():self.assertEqual(new[id][k],v)
        self.assertTrue(all(n.get("verified") is False for id,n in new.items() if id not in old))
        self.assertGreater(result["stage07_overlay"]["reference_edges"],0)
    def test_actual_eval_numbers(self):
        r=json.loads((ROOT/"stage07-evaluation.json").read_text())
        self.assertEqual(r["operation_train"]["llm"]["correct"],11)
        self.assertEqual(r["operation_dev_frozen_check"]["grounded_rule"]["n"],28)
        self.assertEqual(r["operation_dev_frozen_check"]["grounded_rule"]["correct"],10)
        self.assertEqual(r["reference_pairs"]["grounded_rule"]["correct"],8)
