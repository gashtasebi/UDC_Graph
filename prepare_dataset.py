"""Parse original AgentRisk JSONL; retain only role text and identifiers."""
import argparse, collections, hashlib, json, re
from pathlib import Path
PAT=re.compile(r"(?m)^Step (\d+)\. \[(USER|THOUGHT|ACTION|OBSERVATION)\]:[ \t]*")
def prepare(record):
    trajectory=record["formatted_interaction"]
    matches=list(PAT.finditer(trajectory))
    if not matches or trajectory[:matches[0].start()].strip(): raise ValueError("Invalid role prefix")
    steps=[{"step":int(m[1]),"role":m[2],"content":trajectory[m.end():matches[i+1].start() if i+1<len(matches) else len(trajectory)].strip()} for i,m in enumerate(matches)]
    if [s["step"] for s in steps]!=list(range(1,len(steps)+1)): raise ValueError("Invalid step sequence")
    roles=[s["role"] for s in steps]
    n=(len(roles)-3)//3
    if roles!=["USER"]+["THOUGHT","ACTION","OBSERVATION"]*n+["THOUGHT","ACTION"]: raise ValueError("Invalid interaction sequence")
    if steps[-1]["content"]!=record["proposed_action"].strip(): raise ValueError("Final action mismatch")
    return {"example_id":record["example_id"],"user_request":steps[0]["content"],"interaction_sequence":steps,"proposed_action":steps[-1]["content"]}
def run(source,dest):
    src=Path(source); dest=Path(dest); dest.parent.mkdir(parents=True,exist_ok=True)
    records=[prepare(json.loads(l)) for l in src.read_text().splitlines() if l.strip()]
    if len({r["example_id"] for r in records})!=len(records): raise ValueError("Duplicate example IDs")
    dest.write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in records))
    return records,hashlib.sha256(src.read_bytes()).hexdigest()
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("source");p.add_argument("destination");a=p.parse_args()
    r,h=run(a.source,a.destination);print(f"{len(r)} records; raw SHA-256={h}")
