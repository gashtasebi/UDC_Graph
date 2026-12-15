import unittest,json,re,subprocess,shutil,tempfile
from pathlib import Path
from build_explorer import generate
class TestExplorer(unittest.TestCase):
    def test_embedded_real_graph(self):
        base=Path(__file__).parent
        r=json.loads((base/"graph-pilot.json").read_text())
        h=generate(r,(base/"explorer_template.html").read_text())
        payload=re.search(r'<script id="embedded" type="application/json">(.*?)</script>',h,re.S).group(1)
        self.assertEqual(json.loads(payload),r);self.assertEqual(len(r["nodes"]),81);self.assertEqual(len(r["edges"]),94)
        self.assertIn("pointermove",h);self.assertIn("candidate_label",h)
    def test_script_escape(self):
        h=generate({"schema":"udc-multigraph-1","label":"</script><script>bad</script>"},"__GRAPH_JSON__")
        self.assertNotIn("</script>",h);self.assertEqual(json.loads(h)["label"],"</script><script>bad</script>")
    @unittest.skipUnless(shutil.which("node"),"Node optional for JS syntax check")
    def test_js_syntax(self):
        h=Path(__file__).with_name("explorer_template.html").read_text()
        js=h.split("<script>")[1].split("</script>")[0]
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"viewer.js";p.write_text(js);subprocess.run(["node","--check",str(p)],check=True)
