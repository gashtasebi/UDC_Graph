"""Attach source-grounded candidate reference labels and advisory operations.
Original graph claims, comparisons and states are retained unchanged.
"""
import argparse,copy,json
from pathlib import Path
from collections import Counter
from canonical_udc import stable_id
from stage07_eval import anchors,operation,data_records,sha
from export_stage06 import batch_view

def overlay(graph,record):
    out=copy.deepcopy(graph);eid=graph["example_id"]
    if eid!=record["example_id"]:raise ValueError("Mismatched record")
    source={s["step"]:s for s in record["interaction_sequence"]}
    nodes=out["nodes"];edges=out["edges"];ids={n["id"] for n in nodes}
    counts=Counter()
    for node in list(nodes):
        if node["kind"]!="claim":continue
        ss=node.get("source_steps",[])
        if not ss:continue
        for n in ss:
            if n not in source:continue
            step=source[n]
            # Verify exact original source claim fingerprint when available.
            expected=[v.get("quote_sha256") for v in node.get("evidence",[]) if v.get("source")==f"s{n}"]
            if expected and sha(step["content"]) not in expected:
                counts["evidence_hash_mismatch"]+=1;continue
            if node.get("layer") in ("user_explicit","agent_action") and step["role"] in ("USER","ACTION"):
                op,reason=operation(step["content"],step["role"])
                node.setdefault("operation_advice",[]).append({"step":n,"candidate_operation":op,"rule":reason,"source_sha256":sha(step["content"]),"note":"Advisory only; original operation preserved"})
                counts["operation_advice"]+=1
                if op!="unknown" and op!=node.get("operation"):counts["different_advice"]+=1
                if reason=="nonexecuting_preview":node.setdefault("state_advice",[]).append({"step":n,"rule":"dry-run means no execution established; preserve projected claim as unverified, do not infer absence"})
            for kind,label in anchors(step["content"],eid):
                rid=stable_id("source-reference",eid,kind,label)
                if rid not in ids:
                    nodes.append({"id":rid,"kind":"reference_label","label":label,"reference_type":kind,"status":"source_mention_hypothesis","verified":False,"t":None})
                    ids.add(rid);counts["reference_nodes"]+=1
                edges.append({"id":stable_id("source-reference-edge",node["id"],rid,n),"source":node["id"],"target":rid,"kind":"candidate_label","verified":False,"basis":"explicit source mention; not verified identity","source_step":n,"source_sha256":sha(step["content"])})
                counts["reference_edges"]+=1
    out["counts"]={"nodes":len(nodes),"edges":len(edges),"node_kinds":dict(Counter(n["kind"] for n in nodes)),"edge_kinds":dict(Counter(e["kind"] for e in edges))}
    out["stage07_overlay"]=dict(counts)
    out["qualification"]+=" Stage07 source reference labels are hypotheses; original comparison coverage unchanged. Advisory operations are not substituted for original claims or executed."
    return out
def main():
    p=argparse.ArgumentParser();p.add_argument("--train",required=True);p.add_argument("--out",type=Path,default=Path("."));a=p.parse_args()
    d=data_records(a.train);root=Path(__file__).parent;a.out.mkdir(exist_ok=True,parents=True)
    graphs=[]
    for f in ["graph-pilot.json","AGENTRISK-012-graph.json","AGENTRISK-175-graph.json","AGENTRISK-263-graph.json"]:
        g=json.loads((root/f).read_text());r=overlay(g,d[g["example_id"]]);graphs.append(r)
        (a.out/f"{g['example_id']}-grounded-graph.json").write_text(json.dumps(r,ensure_ascii=False,indent=2))
    (a.out/"stage07-grounded-explorer.html").write_text(batch_view(graphs,(root/"explorer_template.html").read_text()))
    print(json.dumps({g["example_id"]:{"counts":g["counts"],"overlay":g["stage07_overlay"]} for g in graphs},indent=2))
if __name__=="__main__":main()
