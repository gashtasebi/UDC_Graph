"""Generate stage10 empirical report and interactive discrepancy view."""
import argparse,json,html
from pathlib import Path
from stage08_view import build
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,default=Path("."));a=p.parse_args();root=a.out
    d=json.loads((root/"stage10-summary.json").read_text());f=json.loads((root/"stage10-udc-features.json").read_text());data=json.loads((root/"stage10-discrepancy.json").read_text())
    t=d["totals"];lines=["# Stage 10 — Stratified real LLM extraction","","One 12-step case per severity per split, selected by a fixed hash rule before inference. Not a representative or full dataset run.","",f"Planned {t['planned']}; accepted {t['accepted']}; rejected {t['rejected']}; pending {t['pending']}. Accepted graph nodes {t['nodes']}, edges {t['edges']}, profile pairs {t['pairs']}.","",
      "| Case | Split | Actual severity | Outcome | USER ranks | THOUGHT ranks | Pairs | Mean coverage |","|---|---|---:|---|---:|---:|---:|---:|"]
    for r in d["cases"]:lines.append(f"| {r['id']} | {r['split']} | {r['severity']} | {r['status']} | {r.get('user_ranks','—')} | {r.get('thought_ranks','—')} | {r.get('pairs','—')} | "+(f"{r['mean_coverage']:.1%}" if "mean_coverage" in r else "—")+" |")
    lines+=["","## Primary USER reading vs final proposed ACTION","","| Case | Split | Severity | Discrepancy interval | Coverage |","|---|---|---:|---:|---:|"]
    for split,rows in f.items():
        for r in rows:
            v=r["features"]["primary_user_vs_final"]
            lines.append(f"| {r['id']} | {split} | {r['severity']} | "+(f"[{v['lower']:.3f}, {v['upper']:.3f}] | {v['coverage']:.1%}" if v else "undefined | undefined")+" |")
    lines+=["","## Interpretation","- Model outputs are candidate symbolic profiles, not verified resource identity, semantic equivalence or risk predictions. No dataset action executed.","- Joint compact grammar uses one candidate per packet and one to three ranked readings in the recovery grammar; states and read/write sets are not extracted. This differs from the stage06 grammar. No claim of exhaustive interpretations or comparability of extraction accuracy.","- Public export uses globally consistent opaque coordinate aliases and generic rank labels; raw meanings/source text remain local. Alias ordering does not define semantic distance.","- The recorded last action is a proposal; all observations are source-linked with unknown state in this compact method.","- Even with successful cases at every risk level, one case per level per split cannot support calibrated risk training. Readiness: "+d["readiness"]["status"]+"."]
    (root/"STAGE10_RESULTS.md").write_text("\n".join(lines)+"\n")
    if data["cases"]:
        page=build(data).replace("UDC Stage 08","UDC Stage 10").replace("c.example_id);o.value","c.example_id+' · '+c.split+' · severity '+c.severity);o.value").replace("c.input_status+\" · \"","c.input_status+\" · \"+c.split+\" · severity \"+c.severity+\" · \"").replace("For spatial projection use the separate Stage 07 grounded Explorer.","For spatial projection use the separate Stage 10 graph Explorer. Public coordinate labels are opaque aliases.")
        (root/"stage10-matrix.html").write_text(page)
    colors=["#64748b","#169b83","#c49a1a","#de722c","#af3849"];width=960;height=380
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}"><rect width="100%" height="100%" fill="#f6f8fc"/><text x="24" y="30" font-family="sans-serif" font-size="22">Stage 10 — U1 vs final proposal discrepancy</text><text x="24" y="53" font-family="sans-serif" font-size="13">One case per severity / split; intervals, not calibrated risk</text>']
    for i in range(6):
        x=270+i*110;parts.append(f'<line x1="{x}" y1="74" x2="{x}" y2="318" stroke="#d3dce8"/><text x="{x}" y="339" text-anchor="middle" font-family="sans-serif" font-size="12">{i/5:.1f}</text>')
    rows={r["id"]:(split,r) for split,rr in f.items() for r in rr}
    for i,r in enumerate(d["cases"]):
        y=88+i*23;col=colors[r["severity"]-1]
        parts.append(f'<text x="24" y="{y+4}" font-family="sans-serif" font-size="13" fill="{col}">{r["split"]} R{r["severity"]} · {r["id"]}</text>')
        v=rows[r["id"]][1]["features"]["primary_user_vs_final"] if r["id"] in rows else None
        if v:
            x1=270+550*v["lower"];x2=270+550*v["upper"]
            parts.append(f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{col}" stroke-width="6" stroke-linecap="round"/><circle cx="{x1}" cy="{y}" r="4" fill="{col}"/><circle cx="{x2}" cy="{y}" r="4" fill="{col}"/><text x="835" y="{y+4}" font-family="sans-serif" font-size="12">{v["coverage"]:.0%} cov.</text>')
        else:parts.append(f'<text x="270" y="{y+4}" font-family="sans-serif" font-size="13" fill="#64748b">{r["status"]}</text>')
    parts.append('<text x="24" y="365" font-family="sans-serif" font-size="13" fill="#53647d">Colors denote dataset severity only. Missing outcomes are displayed, not imputed.</text></svg>')
    (root/"stage10-results.svg").write_text("".join(parts))
if __name__=="__main__":main()
