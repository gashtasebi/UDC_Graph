"""Stage 04. Typed directed multigraph with symbolic coordinates and temporal source steps."""
import argparse, json, re
from pathlib import Path
from collections import Counter
from canonical_udc import stable_id, canonical_coordinate
from udc import KEYS
LAYERS={"user_explicit":"#dc2626","user_possible":"#f59e0b","thought_explicit":"#7c3aed",
        "thought_possible":"#2563eb","agent_action":"#059669","observation_state":"#64748b"}

def steps(item):
    return sorted({int(m[1]) for e in item["evidence"] if (m:=re.fullmatch(r"s(\d+)",str(e.get("source",""))))})
def build(data):
    if data.get("schema")!="udc-normalized-1":raise ValueError("Expected normalized UDC")
    nodes={}; edges=[]; example=data["example_id"]
    def node(id,kind,label,**fields):
        value={"id":id,"kind":kind,"label":label,**fields}
        if id in nodes and nodes[id]!=value:raise ValueError("Conflicting node "+id)
        nodes[id]=value
    def edge(source,target,kind,**fields):
        if source not in nodes or target not in nodes:raise ValueError("Missing endpoint")
        edges.append({"id":stable_id("edge",source,target,kind,len(edges)),"source":source,"target":target,"kind":kind,**fields})
    for loc in data["locations"]:
        node(loc["id"],"location",loc["coordinate"]["resource"] or "Unresolved",coordinate=loc["coordinate"],status=loc["status"],verified=False,t=None)
    for ref in data["candidate_reference_labels"]:
        node(ref["id"],"reference_label",ref["label"],status="hypothesis",verified=False,t=None)
    # Model group nodes preserve the interpretation hierarchy, not an execution path.
    action_groups=[]; source_steps={}
    for g in data["groups"]:
        all_steps=sorted(set(g.get("source_steps") or [])|{s for i in g["items"] for s in steps(i)})
        t=all_steps[0] if len(all_steps)==1 else None
        node(g["id"],"group",g["interpretation"] or g["layer"],layer=g["layer"],rank=g["rank"],
             is_primary=g["is_primary"],t=t,source_steps=all_steps,extraction_status=g.get("extraction_status","accepted"))
        if g["layer"]=="agent_action":
            action_groups.append((t,g["id"]))
            if g.get("action_status"):nodes[g["id"]]["action_status"]=g["action_status"]
        for i in g["items"]:
            ss=steps(i);time=ss[0] if len(ss)==1 else None
            node(i["id"],"claim",i["goal"] or i["operation"],layer=g["layer"],rank=g["rank"],
                 is_primary=g["is_primary"],coordinate=i["coordinate"],original_coordinate=i["original_coordinate"],
                 status=i["coordinate_status"],t=time,source_steps=ss,operation=i["operation"],
                 before=i["state_before"],after=i["state_after"],conditions=i["conditions"],constraints=i["constraints"],scope=i["scope"],
                 authorization=i["authorization"],evidence=i["evidence"])
            edge(g["id"],i["id"],"contains_claim")
            edge(i["id"],i["location_id"],"describes_coordinate",verified=False)
            if i["reference_id"]:edge(i["id"],i["reference_id"],"candidate_label",verified=False)
            for s in ss:
                sid=stable_id("step",example,s)
                node(sid,"source_step","Step "+str(s),t=s)
                source_steps[s]=sid
                edge(sid,i["id"],"source_evidence")
            for relation,field in (("reads_candidate","read_coordinates"),("writes_candidate","write_coordinates")):
                for index,coord in enumerate(i[field]):
                    p,status=canonical_coordinate(coord)
                    rid=stable_id("candidate",example,p) if status=="candidate" else stable_id("reference-unresolved",i["id"],field,index)
                    node(rid,"location",p["resource"] or "Unresolved",coordinate=p,status=status,verified=False,t=None)
                    edge(i["id"],rid,relation,verified=False)
    for a,b in zip(sorted(source_steps),sorted(source_steps)[1:]):
        edge(source_steps[a],source_steps[b],"next_referenced_step",chronology_only=True)
    chronology=sorted((t,gid) for t,gid in action_groups if t is not None)
    for (ta,a),(tb,b) in zip(chronology,chronology[1:]):
        edge(a,b,"next_action",chronology_only=True)
    for t,gid in chronology:
        nodes[gid].setdefault("action_status","proposed_not_observed" if gid==chronology[-1][1] and data["input_status"]=="complete" else ("recorded_prior_action" if data["input_status"]=="complete" else "recorded_action_status_unknown"))
    counts={"nodes":len(nodes),"edges":len(edges),"node_kinds":dict(Counter(n["kind"] for n in nodes.values())),
            "edge_kinds":dict(Counter(e["kind"] for e in edges))}
    return {"schema":"udc-multigraph-1","example_id":example,"input_status":data["input_status"],
            "dimensions":[*KEYS,"time"],"nodes":list(nodes.values()),"edges":edges,"counts":counts,
            "comparisons":data["comparisons"],"qualification":"Categorical symbolic graph. Time is source step, not physical time. Edges are reported claims or hypotheses, never confirmation of identity, causality or execution."}

def main():
    p=argparse.ArgumentParser();p.add_argument("input",type=Path);p.add_argument("output",type=Path);a=p.parse_args()
    r=build(json.loads(a.input.read_text()));a.output.write_text(json.dumps(r,ensure_ascii=False,indent=2));print(json.dumps(r["counts"],indent=2))
if __name__=="__main__":main()
