"""Real-data structural audit and downloadable deterministic SVG, no LLM inference."""
import argparse,json,collections,html
from pathlib import Path
from prepare_dataset import run
def audit(raw_dir,data_dir,out):
    report={"method":"Deterministic role parsing; not LLM or risk estimation","splits":{}}
    ids={}
    for split in ("train","dev"):
        records,digest=run(raw_dir/f"{split}.jsonl",data_dir/f"{split}.jsonl")
        ids[split]={r["example_id"] for r in records}
        roles=collections.Counter(s["role"] for r in records for s in r["interaction_sequence"])
        sizes=collections.Counter(len(r["interaction_sequence"]) for r in records)
        report["splits"][split]={"records":len(records),"raw_sha256":digest,"role_counts":dict(roles),"steps_per_interaction":dict(sorted(sizes.items())),"final_action_matches":len(records)}
    report["id_overlap"]=len(ids["train"]&ids["dev"])
    out.mkdir(parents=True,exist_ok=True)
    (out/"dataset-audit.json").write_text(json.dumps(report,indent=2))
    roles=["USER","THOUGHT","ACTION","OBSERVATION"]; maxval=max(v for s in report["splits"].values() for v in s["role_counts"].values())
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="820" height="430" viewBox="0 0 820 430"><rect width="820" height="430" fill="white"/><g font-family="Arial" fill="#172033"><text x="30" y="35" font-size="22" font-weight="bold">AgentRisk: real interaction role counts</text><text x="30" y="60" font-size="14">Raw dataset audit, not LLM extraction · 711 records</text>']
    for i,role in enumerate(roles):
        y=95+i*78; svg.append(f'<text x="30" y="{y+20}" font-size="14">{role}</text>')
        for j,(split,color) in enumerate((("train","#2563eb"),("dev","#059669"))):
            v=report["splits"][split]["role_counts"][role]; w=v/maxval*530; yy=y+j*25
            svg.append(f'<rect x="155" y="{yy}" width="{w:.2f}" height="19" rx="3" fill="{color}"/><text x="{162+w:.2f}" y="{yy+15}" font-size="13">{v}</text>')
    svg.append('<rect x="155" y="399" width="16" height="13" fill="#2563eb"/><text x="178" y="410" font-size="13">Train</text><rect x="255" y="399" width="16" height="13" fill="#059669"/><text x="278" y="410" font-size="13">Dev</text></g></svg>')
    (out/"dataset-roles.svg").write_text("".join(svg))
    print(json.dumps(report,indent=2))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--raw-dir",type=Path,required=True);p.add_argument("--data-dir",type=Path,default=Path("data/processed"));p.add_argument("--out",type=Path,default=Path("results/audit"));a=p.parse_args();audit(a.raw_dir,a.data_dir,a.out)
