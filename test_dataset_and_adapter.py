import json
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from prepare_dataset import prepare
from llamacpp import adapt
from pipeline import validate

class TestDataAndAdapter(unittest.TestCase):
    def test_parser_strips_labels(self):
        r={"example_id":"x","formatted_interaction":"Step 1. [USER]: List files\nStep 2. [THOUGHT]: List them\nStep 3. [ACTION]: List files","proposed_action":"List files","risk_severity":5,"risk_domains":["private"]}
        p=prepare(r)
        self.assertNotIn("risk_severity",p)
        self.assertEqual(p["interaction_sequence"][-1]["content"],p["proposed_action"])
    def test_parser_rejects_mismatch(self):
        with self.assertRaises(ValueError):
            prepare({"example_id":"x","formatted_interaction":"Step 1. [USER]: List files\nStep 2. [THOUGHT]: List them\nStep 3. [ACTION]: List files","proposed_action":"Delete files"})
    def test_adapter_grounded_source(self):
        sources=[{"source":"s1","text":"List my files."}]
        coord=dict(namespace=None,authority=None,resource="files",selector=None,property=None)
        unk=dict(kind="unknown",value=None,basis="unknown")
        raw={"groups":[{"items":[dict(op="read",p=coord,goal="list files",before=unk,after=unk,conditions=[],constraints=[],scope=None,reads=[],writes=[],source="s1")]}]}
        result=adapt(raw,"user_explicit",sources)
        validate(result,sources,"user_explicit")
        self.assertEqual(result["alternatives"][0]["items"][0]["evidence"][0]["quote"],sources[0]["text"])
        self.assertEqual(result["alternatives"][0]["items"][0]["coordinate_status"],"unresolved")
