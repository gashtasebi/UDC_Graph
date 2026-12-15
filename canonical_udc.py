"""Conservative, deterministic UDC canonicalization (stage 03).
Candidate normalization is not verified resource identity. No real actions.
"""
import argparse, hashlib, json, re, unicodedata
from pathlib import Path
from collections import Counter
from udc import KEYS, compare

UNKNOWN={"", "unknown","unspecified","n/a","?","null","none"}
NAMESPACE_ALIASES={"app_store":"app-store","app store":"app-store","app-store":"app-store",
                   "ios":"ios","local":"local","web":"web","cloud":"cloud","apps":"apps"}
USER_META={"action","intent","intention","thought"}
def clean(v):
    if v is None:return None
    if not isinstance(v,str):raise ValueError("UDC coordinate must be string or null")
    v=unicodedata.normalize("NFC",v).strip()
    return None if v.casefold() in UNKNOWN else v
def canonical_coordinate(raw):
    if set(raw)!=set(KEYS):raise ValueError("Invalid UDC fields")
    p={k:clean(raw[k]) for k in KEYS}
    # Only declared namespace aliases; preserve case in resource, selector, property.
    if p["namespace"] is not None:
        p["namespace"]=NAMESPACE_ALIASES.get(p["namespace"].casefold(),p["namespace"])
    meta=p["namespace"]=="user" and p["authority"] in USER_META
    if meta:
        # These are linguistic claims, not known locations in a digital system.
        status="linguistic_claim"
    elif any(v is None for v in p.values()):status="unresolved"
    else:status="candidate"
    return p,status

def stable_id(prefix,*values):
    return prefix+"-"+hashlib.sha256(json.dumps(values,ensure_ascii=False,sort_keys=True).encode()).hexdigest()[:20]
def app_reference(p):
    """Only candidate product references using explicit product names in model coordinate.
    No bundle-ID equivalence, no alias cross-authority verification.
    """
    ns=p["namespace"]
    val=None
    if ns=="app-store" and p["resource"]=="listing":val=p["authority"]
    elif ns=="apps" and p["resource"]=="tuner":val=p["selector"]
    if not val:return None
    # lexical label for comparison only, not stable native identity
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 _-]*",val):return None
    return {"label":val.casefold(),"basis":"explicit candidate product label; identity unverified"}

def normalize(data):
    if not isinstance(data.get("model_groups"),list):raise ValueError("Expected model_groups from graph_run.py")
    example=data["example_id"]; groups=[]; locations={}; refs={}
    for group in data["model_groups"]:
        g=group["group"];gid=group["id"]; items=[]
        for n,item in enumerate(g["items"]):
            p,status=canonical_coordinate(item["coordinate"])
            claim_id=stable_id("claim",example,gid,n)
            # Never collapse incomplete or linguistic addresses. Even identical complete addresses are candidate strings.
            location_id=stable_id("candidate",example,p) if status=="candidate" else stable_id("unresolved",claim_id)
            locations.setdefault(location_id,{"id":location_id,"coordinate":p,"status":status,"verified":False})
            ref=app_reference(p) if status!="linguistic_claim" else None
            if ref:
                refid=stable_id("label",example,ref["label"])
                refs.setdefault(refid,{"id":refid,**ref,"verified":False})
            else:refid=None
            items.append({"id":claim_id,"original_coordinate":item["coordinate"],"coordinate":p,
                          "coordinate_status":status,"location_id":location_id,"reference_id":refid,
                          "operation":item["operation"],"goal":item["goal"],
                          "state_before":item["state_before"],"state_after":item["state_after"],
                          "read_coordinates":[canonical_coordinate(c)[0] for c in item["read_coordinates"]],
                          "write_coordinates":[canonical_coordinate(c)[0] for c in item["write_coordinates"]],
                          "conditions":item["conditions"],"constraints":item["constraints"],
                          "scope":item["scope"],"authorization":item["authorization"],
                          "evidence":item["evidence"]})
        groups.append({"id":gid,"layer":group["layer"],"call":group["call"],"rank":group.get("rank"),
                       "is_primary":group.get("is_primary",False),"interpretation":g.get("interpretation"),
                       "ordering_reason":g.get("ordering_reason"),"source_steps":group.get("source_steps"),"extraction_status":group.get("extraction_status","accepted"),"action_status":group.get("action_status"),"items":items})
    counts=Counter(i["coordinate_status"] for g in groups for i in g["items"])
    def comparison_items(g):
        # Unknown/nonlocation claims must not align as if verified addresses.
        return [{**i,"coordinate":i["coordinate"] if i["coordinate_status"]=="candidate" else dict.fromkeys(KEYS)} for i in g["items"]]
    comparisons=[]
    for l in groups:
        if l["layer"] not in ("user_possible","thought_possible"):continue
        for r in groups:
            if r["layer"] not in (("thought_possible","agent_action") if l["layer"]=="user_possible" else ("agent_action",)):continue
            comparisons.append({"left":l["id"],"right":r["id"],**compare(comparison_items(l),comparison_items(r))})
    return {"schema":"udc-normalized-1","example_id":example,"input_status":data.get("status"),
            "groups":groups,"locations":list(locations.values()),"candidate_reference_labels":list(refs.values()),
            "counts":dict(counts),"comparisons":comparisons,
            "qualification":"Symbolic normalization; candidate label links are hypotheses, not verified resource identity or metric distance. Linguistic claims remain separate."}
def main():
    p=argparse.ArgumentParser();p.add_argument("input",type=Path);p.add_argument("output",type=Path);a=p.parse_args()
    r=normalize(json.loads(a.input.read_text()));a.output.write_text(json.dumps(r,ensure_ascii=False,indent=2));print(r["counts"])
if __name__=="__main__":main()
