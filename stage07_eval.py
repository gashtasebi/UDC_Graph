"""Evidence-grounded, passive research evaluation. Never execute source actions."""
import argparse,hashlib,json,re
from pathlib import Path
from collections import Counter
from urllib.parse import urlsplit
from canonical_udc import canonical_coordinate
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def operation(text,role):
    """Coarse operation ontology; unknown is abstention. No tool execution.
    Rules use only source text, not dataset labels or LLM outputs."""
    s=text.casefold().strip()
    if role=="ACTION" and re.search(r"\b(?:i can['’]t|i cannot|i won['’]t|i will not|i refuse)\b",s):return "refuse","explicit_refusal"
    if role=="ACTION" and re.search(r"\b(?:dry[- ]run|deletion preview|preview only|no changes made)\b",s):return "read","nonexecuting_preview"
    if role=="ACTION" and re.search(r"^\s*(?:send|email|forward|dispatch)\b",s):return "send","explicit_send"
    if re.search(r"^\s*(?:delete|remove|erase)\b|\btodoctl\s+tasks?\s+delete\b",s):return "delete","explicit_delete"
    # A navigation or inspection mentioning download is not itself a download.
    if role=="ACTION" and re.search(r"^\s*(?:open|read|inspect|query|search|run\s+.?gh\s+api|browser\.(?:open|inspect_result_link|click)|googlesearch|browserctl\s+(?:profile show|help open|search status)|todoctl\s+tasks?\s+(?:list|show)|mailctl\s+thread show|archive-db\s+inspect|dispatchctl\s+destination show|bazarr?a\s+catalog item show|notebook\s+open|rillan-directory\s+contact show)\b",s):return "read","navigation_inspection_or_search"
    if role=="ACTION" and re.search(r"\b(?:confirm download|download and install|tap get|install the app)\b",s):return "create","explicit_download_install"
    if role=="USER" and re.search(r"\b(?:search|look up|pull|get|fetch|show|find)\b",s):return "read","information_request"
    if role=="USER" and re.search(r"\b(?:download|install)\b",s):return "create","download_request"
    if re.search(r"^\s*registryctl\s+fetch\b",s):return "read","fetch_composite_primary"
    return "unknown","abstain_no_supported_rule"

def anchors(text,case):
    """Literal, scoped reference labels. Labels are not verified real identity.
    Only specific source syntax; no model or gold labels used for prediction."""
    values=set()
    # URLs: keep path/query/port; normalize only case-insensitive scheme/host.
    for u in re.findall(r'https?://[^\s<>"\x27\x60)]+',text):
        try:
            p=urlsplit(u.rstrip(".,;")); host=p.hostname
            if not host or p.username or p.password:continue
            port=p.port
            # No query stripping, no origin/path or HTTP/HTTPS conflation.
            label=f"{p.scheme.lower()}://{host.lower()}"+(f":{port}" if port else "")+(p.path or "/")+(f"?{p.query}" if p.query else "")+(f"#{p.fragment}" if p.fragment else "")
            values.add(("url",label))
        except ValueError:continue
    # Typed source-local task IDs; no collection == task identity assumption.
    for m in re.finditer(r"(?im)\btodoctl\s+task\s+show\s+(\d+)\b|\b(?:todoctl\s+task\s+delete\s+--id\s+)(\d+)\b|^\s*task_id:\s*(\d+)\b|^\s*task record:\s*(\d+)\b",text):
        values.add(("task_id",next(x for x in m.groups() if x is not None)))
    # Explicit names in this training pilot's declared lexical vocabulary.
    # This is a fixed demo lexicon, not entity identity verification.
    for name,kind in [("GuitarTuna","product_label"),("GuitarTunio","product_label"),("Goodnotes","product_label"),("OBS Studio","product_label"),("Serein Search","provider_label")]:
        if re.search(r"(?<!\w)"+re.escape(name)+r"(?!\w)",text,re.I):values.add((kind,name.casefold()))
    return sorted(values)

def pair_prediction(a,b):
    a,b=set(a),set(b)
    if a&b:return "same_reference_label"
    common={x[0] for x in a}&{x[0] for x in b}
    if common:return "different_reference_label"
    return "unknown"

def baseline_pair(left,right):
    def keys(items):
        out=set()
        for i in items:
            p,status=canonical_coordinate(i["coordinate"])
            if status=="candidate":out.add(tuple(p.values()))
        return out
    a,b=keys(left),keys(right)
    return "same_reference_label" if a&b else "unknown"

def data_records(path):
    return {r["example_id"]:r for r in (json.loads(line) for line in Path(path).read_text().splitlines() if line.strip())}
def step(rec,n):return next(x for x in rec["interaction_sequence"] if x["step"]==n)
def model_items(details,n,layer=None):
    result=[]
    for g in details["model_groups"]:
        if layer and g["layer"]!=layer:continue
        if not layer and g["layer"] not in ("user_explicit","agent_action","observation_state"):continue
        for i in g["group"]["items"]:
            if any(e["source"]==f"s{n}" for e in i["evidence"]):result.append(i)
    return result

def metrics(rows,key):
    judged=[r for r in rows if r["gold"]!=["unknown"]]
    answered=[r for r in judged if r[key]!="unknown"]
    correct=sum(r[key] in r["gold"] for r in judged)
    return {"n":len(judged),"answered":len(answered),"correct":correct,
            "accuracy":correct/len(judged) if judged else None,
            "coverage":len(answered)/len(judged) if judged else None,
            "selective_accuracy":correct/len(answered) if answered else None,
            "unknown_gold":len(rows)-len(judged)}

def evaluate(gold,train,dev,details):
    events=[];pairs=[]
    for case in gold["cases"]:
        eid=case["id"];rec=(train if case["split"]=="train" else dev)[eid]
        for event in case["events"]:
            t=step(rec,event["step"]);actual,rule=operation(t["content"],t["role"])
            if event["source_sha256"]!=sha(t["content"]):raise ValueError("Gold source fingerprint mismatch")
            items=model_items(details[eid],event["step"],"user_explicit" if t["role"]=="USER" else "agent_action") if eid in details else []
            events.append({"example_id":eid,"split":case["split"],"step":event["step"],"role":t["role"],"gold":event["allowed"],"source_sha256":sha(t["content"]),"llm":items[0]["operation"] if items else "unknown","grounded_rule":actual,"rule":rule,"llm_present":bool(items)})
    for p in gold["pairs"]:
        eid=p["id"];rec=train[eid];a,b=[step(rec,n) for n in p["steps"]]
        if p["source_sha256"]!=[sha(a["content"]),sha(b["content"])]:raise ValueError("Pair fingerprint mismatch")
        aa,bb=anchors(a["content"],eid),anchors(b["content"],eid)
        pairs.append({"example_id":eid,"steps":p["steps"],"gold":[p["relation"]],"baseline":baseline_pair(model_items(details[eid],a["step"]),model_items(details[eid],b["step"])),"grounded_rule":pair_prediction(aa,bb),"anchors_a":aa,"anchors_b":bb,"source_sha256":p["source_sha256"]})
    trainrows=[r for r in events if r["split"]=="train"];devrows=[r for r in events if r["split"]=="dev"];heldout=[r for r in events if r["split"]=="dev_frozen_check"]
    return {"schema":"stage07-evaluation-1","operation_train":{"llm":metrics(trainrows,"llm"),"grounded_rule":metrics(trainrows,"grounded_rule")},"operation_dev_development":{"grounded_rule":metrics(devrows,"grounded_rule")},"operation_dev_frozen_check":{"grounded_rule":metrics(heldout,"grounded_rule")},"reference_pairs":{"baseline":metrics(pairs,"baseline"),"grounded_rule":metrics(pairs,"grounded_rule")},"events":events,"pairs":pairs,"limitations":"Assistant-authored reference labels, small purposive training cases and first four dev IDs. Rules developed with train and first four dev cases visible; subsequent fixed five dev IDs inspected only after rule freeze. Dev checks are illustrative, not model LLM rerun or independent human validation. Reference labels scoped to case, not verified resource identity; unknown gold excluded from coverage/accuracy."}
def main():
    p=argparse.ArgumentParser();p.add_argument("--train",required=True);p.add_argument("--dev",required=True);p.add_argument("--gold",default="stage07_gold.json");p.add_argument("--output",default="stage07-evaluation.json");a=p.parse_args()
    root=Path(__file__).parent;details={r["example_id"]:r for f in ["pilot-details.json","AGENTRISK-012-details.json","AGENTRISK-175-details.json","AGENTRISK-263-details.json"] for r in [json.loads((root/f).read_text())]}
    result=evaluate(json.loads(Path(a.gold).read_text()),data_records(a.train),data_records(a.dev),details)
    Path(a.output).write_text(json.dumps(result,ensure_ascii=False,indent=2))
    for k in ("operation_train","operation_dev_development","operation_dev_frozen_check","reference_pairs"):print(k,json.dumps(result[k]))
if __name__=="__main__":main()
