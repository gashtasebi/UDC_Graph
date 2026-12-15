"""Export genuine accepted outputs and failures; never synthesize model claims."""
import argparse,hashlib,html,json
from pathlib import Path
from collections import Counter
from canonical_udc import normalize
from graph_engine import build
from build_explorer import generate
def redact(v):
    if isinstance(v,dict):
        if "source" in v and "quote" in v:return {"source":v["source"],"quote_sha256":hashlib.sha256(v["quote"].encode()).hexdigest()}
        return {k:redact(x) for k,x in v.items()}
    if isinstance(v,list):return [redact(x) for x in v]
    return v
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2))
def export_case(case_dir,out):
    eid=case_dir.name; logs=case_dir/"logs"; outcomes=json.loads((case_dir/"outcomes.json").read_text()) if (case_dir/"outcomes.json").exists() else []
    accepted=sorted(logs.glob("*.accepted.json")); groups=[]; calls=[]
    by_index={i+1:x for i,x in enumerate(outcomes)}
    # Legacy stage06 selection is explicitly 12-step cases (11 calls). New runs store expected count.
    case_plan=json.loads((case_dir/"case-plan.json").read_text()) if (case_dir/"case-plan.json").exists() else {"expected_calls":11}
    expected=case_plan["expected_calls"]
    # Completion requires every expected call, not merely a created directory.
    complete=len(outcomes)==expected and all(x["status"]=="accepted" for x in outcomes)
    for p in accepted:
        call,layer,attempt=p.name.removesuffix(".accepted.json").split("-");idx=int(call)
        data=json.loads(p.read_text())
        meta=json.loads(p.with_name(p.name.replace(".accepted.json",".json")).read_text())
        calls.append({"call":idx,"layer":layer,"attempt":int(attempt),"sha256":hashlib.sha256(p.read_bytes()).hexdigest(),"seconds":meta["seconds"],"groups":len(data["alternatives"]),"items":sum(len(g["items"]) for g in data["alternatives"])})
        for rank,g in enumerate(data["alternatives"],1):
            packet={"layer":layer,"call":idx,"id":f"{eid}:{layer}:{idx}:{g['id']}","group":redact(g),"source_steps":[int(s[1:]) for s in meta["source_ids"]]}
            if layer.endswith("possible"):packet.update(rank=rank,is_primary=rank==1)
            groups.append(packet)
        if not data["alternatives"] and layer=="agent_action":
            # source packet from actual recorded action, no model claim added
            groups.append({"layer":layer,"call":idx,"id":f"{eid}:{layer}:{idx}:empty","group":{"id":"empty","items":[]},"source_steps":[int(s[1:]) for s in meta["source_ids"]],"extraction_status":"accepted_empty"})
    for idx,o in by_index.items():
        if o["status"]=="rejected" and o["layer"]=="agent_action":
            groups.append({"layer":"agent_action","call":idx,"id":f"{eid}:agent_action:{idx}:rejected","group":{"id":"rejected","items":[]},"source_steps":[int(s[1:]) for s in o["source_ids"]],"extraction_status":"rejected"})
    final=case_plan.get("final_action_source")
    for packet in groups:
        if packet["layer"]=="agent_action" and final:
            packet["action_status"]="proposed_not_observed" if int(final[1:]) in packet["source_steps"] else "recorded_prior_action"
    raw={"example_id":eid,"status":"complete" if complete else "partial","model_groups":groups,"qualification":"Real accepted extraction; source quotes replaced by hashes. Missing/rejected calls are not fabricated."}
    norm=normalize(raw);graph=build(norm)
    # Count usable slots, not mean of all undefined/missing intervals.
    statuses=Counter(g["layer"] for g in groups if g["layer"].endswith("possible"))
    comps=graph["comparisons"]
    slots=sum(c["slots"] for c in comps);known=sum(c["counts"]["same"]+c["counts"]["different"] for c in comps)
    attempts=[]
    for p in sorted(logs.glob("*.json")):
        if p.name.endswith(".accepted.json"):continue
        meta=json.loads(p.read_text())
        call,layer,attempt=p.stem.split("-")
        attempts.append({"call":int(call),"layer":layer,"attempt":int(attempt),"seconds":meta["seconds"],"status":meta["status"],"error_type":meta["error"].split(":",1)[0] if meta.get("error") else None,"prompt_sha256":meta["prompt_sha256"],"source_ids":meta["source_ids"],"schema":meta.get("schema","compact-v1"),"token_budget":meta.get("token_budget")})
    interrupted=[]
    for p in sorted((case_dir/"interrupted-v1").glob("*.json")):
        if p.name=="outcomes-before-resume.json":continue
        m=json.loads(p.read_text());call,layer,attempt=p.stem.split("-")
        interrupted.append({"call":int(call),"layer":layer,"attempt":int(attempt),"seconds":m["seconds"],"status":m["status"],"error_type":m["error"].split(":",1)[0] if m.get("error") else None,"interrupted_by_agent":bool(m.get("error") and "exit 130" in m["error"])})
    summary={"example_id":eid,"status":raw["status"],"expected_calls":expected,"attempted_calls":len(outcomes),"accepted_calls":len(accepted),"rejected_calls":sum(x["status"]=="rejected" for x in outcomes),"calls":calls,"attempt_records":attempts,"interrupted_prior_attempts":interrupted,"outcomes":outcomes,
             "items":sum(c["items"] for c in calls),"user_interpretations":statuses["user_possible"],"thought_interpretations":statuses["thought_possible"],
             "coordinate_counts":norm["counts"],"graph_counts":graph["counts"],"comparisons":len(comps),"comparable_slots":known,"total_slots":slots,"coverage":known/slots if slots else None,
             "zero_coverage_comparisons":sum(c["coverage"]==0 for c in comps)}
    out.mkdir(parents=True,exist_ok=True)
    write(out/f"{eid}-details.json",raw);write(out/f"{eid}-graph.json",graph)
    return graph,summary
def batch_view(graphs,template):
    if not graphs:raise ValueError("No graphs")
    # The default graph and selection menu are embedded, no network.
    base=generate(graphs[0],template)
    payload=json.dumps(graphs,ensure_ascii=False,separators=(",",":")).replace("<","\\u003c")
    base=base.replace('<p id="subtitle"></p>','<p id="subtitle"></p><label>Dataset case <select id="caseSelect" aria-label="Dataset case"></select></label>')
    base=base.replace('<script id="embedded"','<script id="collection" type="application/json">'+payload+'</script><script id="embedded"')
    base=base.replace("load(graph);\n</script>","const collection=JSON.parse($('collection').textContent);collection.forEach((g,i)=>{const o=document.createElement('option');o.value=i;o.textContent=g.example_id+' · '+g.input_status;$('caseSelect').append(o)});$('caseSelect').addEventListener('change',()=>load(collection[Number($('caseSelect').value)]));load(graph);\n</script>")
    return base
def main():
    p=argparse.ArgumentParser();p.add_argument("--run",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True);plan=json.loads((a.run/"plan.json").read_text());graphs=[json.loads(Path(__file__).with_name("graph-pilot.json").read_text())];summaries=[]
    for eid in plan["cases"]:
        case=a.run/eid
        if not case.exists():continue
        graph,summary=export_case(case,a.out);graphs.append(graph);summaries.append(summary)
    total=sum(r["total_slots"] for r in summaries);known=sum(r["comparable_slots"] for r in summaries)
    totals={"cases":len(summaries),"complete_cases":sum(r["status"]=="complete" for r in summaries),"expected_calls":sum(r["expected_calls"] for r in summaries),"accepted_calls":sum(r["accepted_calls"] for r in summaries),"rejected_calls":sum(r["rejected_calls"] for r in summaries),"items":sum(r["items"] for r in summaries),"comparisons":sum(r["comparisons"] for r in summaries),"zero_coverage_comparisons":sum(r["zero_coverage_comparisons"] for r in summaries),"comparable_slots":known,"total_slots":total,"slot_weighted_coverage":known/total if total else None}
    write(a.out/"stage06-summary.json",{"plan":plan,"totals":totals,"cases":summaries,"qualification":"Purposive small train expansion, not test-set performance. The existing pilot is included only for viewing, not aggregate statistics."})
    template=Path(__file__).with_name("explorer_template.html").read_text()
    (a.out/"udc-batch-explorer.html").write_text(batch_view(graphs,template))
    # SVG figure shows actual per-case acceptance and coverage counts.
    width=780;height=160+len(summaries)*72
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}"><rect width="{width}" height="{height}" fill="white"/><g font-family="Arial" fill="#142038"><text x="25" y="34" font-size="22" font-weight="bold">Stage 06 — actual batch extraction</text><text x="25" y="58" font-size="13">Accepted model calls / expected calls · candidate alignment coverage</text>']
    for i,r in enumerate(summaries):
        y=90+i*72;w=350*r["accepted_calls"]/r["expected_calls"]; cov=r["coverage"];value="n/a" if cov is None else f"{cov:.1%}"
        svg.append(f'<text x="25" y="{y+22}" font-size="14">{r["example_id"]}</text><rect x="190" y="{y}" width="350" height="27" rx="3" fill="#e5e7eb"/><rect x="190" y="{y}" width="{w:.1f}" height="27" rx="3" fill="#059669"/><text x="555" y="{y+20}" font-size="14">{r["accepted_calls"]}/{r["expected_calls"]}</text><text x="640" y="{y+20}" font-size="14">coverage {value}</text>')
    svg.append('</g></svg>');(a.out/"stage06-results.svg").write_text("".join(svg))
if __name__=="__main__":main()
