import unittest,json
from pathlib import Path
from canonical_udc import canonical_coordinate, normalize, app_reference
class TestCanonical(unittest.TestCase):
    def test_unknown_and_alias(self):
        c,s=canonical_coordinate(dict(namespace="App Store",authority="unknown",resource="MyFile",selector="?",property="name"))
        self.assertEqual(c["namespace"],"app-store");self.assertEqual(c["resource"],"MyFile");self.assertIsNone(c["authority"]);self.assertEqual(s,"unresolved")
    def test_case_preserved(self):
        c,s=canonical_coordinate(dict(namespace="local",authority="M",resource="FileA",selector="root",property="Name"))
        self.assertEqual(c["resource"],"FileA");self.assertEqual(c["property"],"Name")
    def test_meta(self):
        _,s=canonical_coordinate(dict(namespace="user",authority="intent",resource="action",selector="do",property="desired"));self.assertEqual(s,"linguistic_claim")
    def test_product_labels_not_verified(self):
        p=dict(namespace="app-store",authority="GuitarTuna",resource="listing",selector="GET",property="download_url")
        self.assertEqual(app_reference(p)["label"],"guitartuna")
        self.assertIsNone(app_reference(dict(namespace="ios",authority="com.guitar tuna",resource="product",selector="rating",property="count")))
    def test_real_pilot(self):
        p=Path(__file__).with_name("pilot-details.json");r=normalize(json.loads(p.read_text()))
        self.assertEqual(sum(r["counts"].values()),22)
        self.assertEqual(len(r["comparisons"]),33)
        self.assertTrue(all(not x["verified"] for x in r["locations"]))
        self.assertEqual(len({i["id"] for g in r["groups"] for i in g["items"]}),22)
        self.assertEqual(len([g for g in r["groups"] if g["is_primary"]]),2)
        self.assertTrue(all(c["coverage"]==0 for c in r["comparisons"]))
