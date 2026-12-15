"""Export genuine compact graph packets; no raw source or potentially sensitive strings."""
import argparse,copy,hashlib,json,collections
from pathlib import Path
from prepare_dataset import prepare
from stage10_run import read,validate
from canonical_udc import normalize
from graph_engine import build
from stage08_discrepancy import case_analysis
from stage09_udc import packet_features,readiness
from export_stage06 import batch_view

def convert(rec,raw):
    validate(raw,rec);seq=rec["interaction_sequence"];steps={str(x["step"]):x for x in seq};groups=[]
    def add(layer,p,rank=None):
        n=int(p["s"]);src=steps[p["s"]];c=dict(zip(("namespace","authority","resource","selector","property"),(p["p"][k] for k in "nhrek")))
        unknown={"status":"unknown","value":None,"basis":"unknown","evidence":[]}
        obs=layer=="observation_state";item={"operation":"unknown" if obs else p["o"],"coordinate":c,"coordinate_status":"candidate" if all(v is not None for v in c.values()) else "unresolved","goal":None if obs else p["m"],"state_before":copy.deepcopy(unknown),"state_after":copy.deepcopy(unknown),"conditions":[],"constraints":[],"scope":None,"authorization":"unknown","read_coordinates":[],"write_coordinates":[],"evidence":[{"source":"s"+p["s"],"quote_sha256":hashlib.sha256(src["content"].encode()).hexdigest()}]}
        gid=f"{rec['example_id']}:{layer}:{n}:{rank or 0}"
        g={"id":"a"+str(rank or 1),"items":[item]};packet={"layer":layer,"call":1,"id":gid,"group":g,"source_steps":[n]}
        if rank is not None:
            g.update(interpretation=p["m"],ordering_reason="Model output order; not independently validated");packet.update(rank=rank,is_primary=rank==1)
        if layer=="agent_action":packet["action_status"]="proposed_not_observed" if n==seq[-1]["step"] else "recorded_prior_action"
        groups.append(packet)
    add("user_explicit",raw["ue"])
    for i,p in enumerate(raw["ur"],1):add("user_possible",p,i)
    add("thought_explicit",raw["te"])
    for i,p in enumerate(raw["tr"],1):add("thought_possible",p,i)
    for s in seq:
        if s["role"] in ("ACTION","OBSERVATION"):add("agent_action" if s["role"]=="ACTION" else "observation_state",raw["events"][str(s["step"])])
    return {"example_id":rec["example_id"],"status":"complete","model_groups":groups}
def anonymize(graph,aliases):
    """Coordinate aliases preserve exact field equality globally in this export;
    no raw lexical outputs are published. No distance derived from alias ordering."""
    g=copy.deepcopy(graph)
    def alias(k,v):
        if v is None:return None
        key=(k,v)
        if key not in aliases:aliases[key]=f"{k[:3]}-{len(aliases)+1:04d}"
        return aliases[key]
    for n in g["nodes"]:
        for field in ("coordinate","original_coordinate"):
            if field in n:n[field]={k:alias(k,v) for k,v in n[field].items()}
        if n["kind"]=="group":
            n["label"]=n["layer"]+(f" rank {n['rank']}" if n.get("rank") else (f" step {n['t']}" if n.get("t") is not None else ""))
        elif n["kind"]=="claim":n["label"]=n["operation"]
        elif n["kind"]=="location":n["label"]=n["coordinate"]["resource"] or "Unresolved"
        elif n["kind"]=="reference_label":n["label"]="candidate reference"
        for key in ("scope","constraints","conditions"):
            if key in n:n[key]=None if key=="scope" else []
    # Original strict details may contain original strings; mask coordinates as well.
    for c in g["comparisons"]:
        for d in c["details"]:
            if d.get("coordinate") is not None:d["coordinate"]=[alias(k,v) for k,v in zip(("namespace","authority","resource","selector","property"),d["coordinate"])]
    g["qualification"]+=" Stage10 compact extraction; all states unknown by design; globally assigned opaque field aliases preserve exact equality, not identity. Rank text withheld in public export."
    return g
def main():
    p=argparse.ArgumentParser();p.add_argument("--run",type=Path,required=True);p.add_argument("--train",required=True);p.add_argument("--dev",required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    plan=json.loads((a.run/"plan.json").read_text());t,th=read(a.train);d,dh=read(a.dev)
    if (th,dh)!=(plan["train_sha256"],plan["dev_sha256"]):raise ValueError("Input fingerprint mismatch")
    index={r["example_id"]:r for r in t+d};graphs=[];summaries=[];analyses=[];features={"train":[],"dev":[]};aliases={}
    for row in plan["sample"]:
        eid=row["id"];dest=a.run/eid;outcome=dest/"outcome.json"
        status=json.loads(outcome.read_text()) if outcome.exists() else {"id":eid,"status":"pending","attempts":[]}
        item={**row,**status}
        if status["status"]=="accepted":
            rec=prepare(index[eid]);raw=json.loads((dest/"accepted.json").read_text())
            g=build(normalize(convert(rec,raw)));g=anonymize(g,aliases);g["severity"]=row["severity"];g["split"]=row["split"]
            g["input_status"]="complete_compact";graphs.append(g)
            c=case_analysis(g);c.update(severity=row["severity"],split=row["split"]);analyses.append(c);features[row["split"]].append({"id":eid,"severity":row["severity"],"features":packet_features(c)})
            item.update(graph_counts=g["counts"],user_ranks=sum(n["kind"]=="group" and n.get("layer")=="user_possible" for n in g["nodes"]),thought_ranks=sum(n["kind"]=="group" and n.get("layer")=="thought_possible" for n in g["nodes"]),pairs=len(c["pairs"]),mean_coverage=sum(p["original"]["coverage"] for p in c["pairs"])/len(c["pairs"]),accepted_sha256=hashlib.sha256((dest/"accepted.json").read_bytes()).hexdigest())
            (a.out/f"{eid}-stage10-graph.json").write_text(json.dumps(g,indent=2))
        summaries.append(item)
    result={"schema":"stage10-results-1","plan":plan,"cases":summaries,"readiness":readiness(features["train"],features["dev"]),"totals":{"planned":len(summaries),"accepted":sum(r["status"]=="accepted" for r in summaries),"rejected":sum(r["status"]=="rejected" for r in summaries),"pending":sum(r["status"]=="pending" for r in summaries),"nodes":sum(g["counts"]["nodes"] for g in graphs),"edges":sum(g["counts"]["edges"] for g in graphs),"pairs":sum(r.get("pairs",0) for r in summaries)}}
    (a.out/"stage10-summary.json").write_text(json.dumps(result,indent=2));(a.out/"stage10-discrepancy.json").write_text(json.dumps({"cases":analyses,"axes":["namespace","authority","resource","selector","property","operation"]},indent=2));(a.out/"stage10-udc-features.json").write_text(json.dumps(features,indent=2))
    if graphs:
        template=(Path(__file__).parent/"explorer_template.html").read_text();page=batch_view(graphs,template).replace("g.example_id+' · '+g.input_status","g.example_id+' · '+g.split+' · severity '+g.severity+' · '+g.input_status").replace("graph.example_id+\" · \"+graph.input_status","graph.example_id+\" · \"+graph.split+\" · severity \"+graph.severity+\" · \"+graph.input_status")
        (a.out/"stage10-explorer.html").write_text(page)
    print(json.dumps(result["totals"]))
if __name__=="__main__":main()
