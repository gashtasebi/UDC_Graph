"""Stage 08: bounded symbolic profile discrepancy, not risk or semantic embeddings."""
import argparse, json, itertools, hashlib
from pathlib import Path
from collections import Counter
from udc import KEYS, compare

LAYERS=("user_explicit","user_possible","thought_explicit","thought_possible","agent_action")
AXES=(*KEYS,"operation")
def scalar(v):
    return v if isinstance(v,str) and v.strip() and v.casefold() not in ("unknown","unspecified","n/a","null","none","?") else None

def operation(c,mode):
    if mode=="advisory":
        advice={scalar(a.get("candidate_operation")) for a in c.get("operation_advice",[])}
        if len(advice)==1 and None not in advice:return next(iter(advice))
    return scalar(c.get("operation"))

def profile(claims,mode="original"):
    result={}
    for axis in AXES:
        values=[operation(c,mode) if axis=="operation" else scalar(c.get("coordinate",{}).get(axis)) for c in claims]
        result[axis]={"values":sorted(set(v for v in values if v is not None)),"unknown":sum(v is None for v in values)}
    return {"axes":result,"domains":sorted(set("linguistic" if c.get("status")=="linguistic_claim" else "digital" for c in claims)),"n":len(claims)}

def axis_distance(a,b,comparable=True):
    # Exact finite set Jaccard on complete observations; unknown may change either set.
    if not comparable:return {"interval":[0.0,1.0],"observed":False,"reason":"incompatible_or_mixed_coordinate_domains"}
    if a["unknown"] or b["unknown"] or not a["values"] or not b["values"]:
        return {"interval":[0.0,1.0],"observed":False,"reason":"missing_field"}
    x,y=set(a["values"]),set(b["values"])
    d=1-len(x&y)/len(x|y)
    return {"interval":[d,d],"observed":True,"reason":"complete_lexical_sets"}

def distance(a,b,weights=None):
    weights=dict.fromkeys(AXES,1.0) if weights is None else weights
    if set(weights)!=set(AXES) or any(not isinstance(v,(int,float)) or not 0<v<float("inf") for v in weights.values()):raise ValueError("positive finite weights required")
    if not a["n"] or not b["n"]:return {"status":"missing_packet","interval":None,"coverage":None,"axes":{}}
    same_domain=a["domains"]==b["domains"] and len(a["domains"])==1
    fields={k:axis_distance(a["axes"][k],b["axes"][k],same_domain or k=="operation") for k in AXES}
    total=sum(weights.values())
    return {"status":"conditional_profile","interval":[sum(weights[k]*fields[k]["interval"][i] for k in AXES)/total for i in (0,1)],"coverage":sum(weights[k] for k in AXES if fields[k]["observed"])/total,"axes":fields}

def strict_items(claims):
    return [{"coordinate":c["coordinate"] if c.get("status")=="candidate" else dict.fromkeys(KEYS),"operation":c["operation"],"state_before":c["before"],"state_after":c["after"]} for c in claims]

def case_analysis(g):
    index={n["id"]:n for n in g["nodes"]}
    groups=[n for n in g["nodes"] if n["kind"]=="group" and n["layer"] in LAYERS]
    groups.sort(key=lambda n:(LAYERS.index(n["layer"]),n.get("rank") or 0,n.get("t") or 0,n["id"]))
    members={n["id"]:[] for n in groups}
    refs={n["id"]:set() for n in groups}
    for e in g["edges"]:
        if e["kind"]=="contains_claim" and e["source"] in members:members[e["source"]].append(index[e["target"]])
    labels={}
    for e in g["edges"]:
        if e["kind"]=="candidate_label" and index[e["target"]].get("status")=="source_mention_hypothesis":
            labels.setdefault(e["source"],set()).add(e["target"])
    for gid,claims in members.items():
        for c in claims:refs[gid].update(labels.get(c["id"],set()))
    packets=[]
    for n in groups:
        gid=n["id"]; c=members[gid]
        packets.append({"id":gid,"layer":n["layer"],"rank":n.get("rank"),"primary":n.get("is_primary",False),"step":n.get("t"),"source_steps":n.get("source_steps",[]),"action_status":n.get("action_status"),"label":n["label"],"status":n.get("extraction_status","accepted"),"original":profile(c),"advisory":profile(c,"advisory"),"reference_labels":[index[x]["label"] for x in sorted(refs[gid])]})
    absent=[k for k in LAYERS if not any(p["layer"]==k and p["original"]["n"] for p in packets)]
    pairs=[]
    for a,b in itertools.combinations(packets,2):
        # Every pair of independent packets, including within rank streams and action chronology.
        left,right=a["id"],b["id"]
        m=distance(a["original"],b["original"]); s=distance(a["advisory"],b["advisory"])
        strict=compare(strict_items(members[left]),strict_items(members[right])) if members[left] and members[right] else None
        x,y=refs[left],refs[right]
        ref={"shared":len(x&y),"union":len(x|y),"jaccard_discrepancy":1-len(x&y)/len(x|y) if x and y else None}
        pairs.append({"left":left,"right":right,"layers":[a["layer"],b["layer"]],"original":m,"advisory":s,"strict":{k:strict[k] for k in ("interval","coverage","counts")} if strict else None,"source_reference":ref})
    return {"example_id":g["example_id"],"input_status":g["input_status"],"missing_streams":absent,"packets":packets,"pairs":pairs}

def summarize(cases):
    out=[]
    for c in cases:
        p=c["pairs"]; valid=[r for r in p if r["original"]["interval"] is not None]
        out.append({"example_id":c["example_id"],"packets":len(c["packets"]),"pairs":len(p),"missing_streams":c["missing_streams"],"mean_coverage":sum(r["original"]["coverage"] for r in valid)/len(valid) if valid else None,"nonzero_coverage":sum(r["original"]["coverage"]>0 for r in valid),"complete_pairs":sum(r["original"]["coverage"]==1 for r in valid),"changed_advisory":sum(r["original"]!=r["advisory"] for r in valid),"strict_nonzero":sum(bool(r["strict"] and r["strict"]["coverage"]) for r in p),"reference_comparable":sum(r["source_reference"]["jaccard_discrepancy"] is not None for r in p)})
    return out
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,default=Path("."));a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    root=Path(__file__).parent
    cases=[]; hashes={}
    for path in sorted(root.glob("AGENTRISK-*-grounded-graph.json")):
        data=path.read_bytes(); hashes[path.name]=hashlib.sha256(data).hexdigest(); cases.append(case_analysis(json.loads(data)))
    if not cases:raise ValueError("No stage07 graphs")
    result={"schema":"udc-profile-discrepancy-1","axes":list(AXES),"weights":dict.fromkeys(AXES,1),"input_sha256":hashes,"cases":cases,"summary":summarize(cases),"qualification":"Lexical profile comparison only, distinct from strict address alignment; not semantic truth, physical distance, risk or execution. Time and rank metadata only."}
    (a.out/"stage08-discrepancy.json").write_text(json.dumps(result,ensure_ascii=False,indent=2))
    print(json.dumps(result["summary"],indent=2))
if __name__=="__main__":main()
