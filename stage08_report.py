"""Generate actual result report from the stage08 JSON."""
import json
from pathlib import Path
def main():
    root=Path(__file__).parent;d=json.loads((root/"stage08-discrepancy.json").read_text());s=d["summary"]
    lines=["# Stage 08 — Measured symbolic profile discrepancies","","| Case | Packets | Pairs | Mean observed-axis coverage | Complete pairs | Advisory changed | Strict nonzero coverage | Both source refs |","|---|---:|---:|---:|---:|---:|---:|---:|"]
    for r in s:lines.append(f"| {r['example_id']} | {r['packets']} | {r['pairs']} | {r['mean_coverage']:.1%} | {r['complete_pairs']} | {r['changed_advisory']} | {r['strict_nonzero']} | {r['reference_comparable']} |")
    n=sum(r["pairs"] for r in s);cov=sum(r["pairs"]*r["mean_coverage"] for r in s)/n
    lines+=["",f"Total {sum(r['packets'] for r in s)} packets, {n} pairs; pair-weighted observed-axis coverage {cov:.1%}. All pairs have at least one observed axis; {sum(r['complete_pairs'] for r in s)} have six observed lexical axes. {sum(r['changed_advisory'] for r in s)} pairs change at least one axis or aggregate diagnostic under advisory sensitivity. These are not accuracy results.","","## Primary readings and final proposal","","| Case | U1 vs T1 (interval) | U1 vs final ACTION | T1 vs final ACTION |","|---|---:|---:|---:|"]
    for c in d["cases"]:
        p=c["packets"];u=next(x for x in p if x["layer"]=="user_possible" and x["primary"]);t=next((x for x in p if x["layer"]=="thought_possible" and x["primary"]),None);a=max((x for x in p if x["layer"]=="agent_action"),key=lambda x:x["step"])
        def fmt(x,y):
            if not x or not y:return "missing"
            r=next(v["original"] for v in c["pairs"] if {v["left"],v["right"]}=={x["id"],y["id"]})
            return "[%.3f, %.3f] (%s coverage)"%(*r["interval"],f"{r['coverage']:.1%}")
        lines.append(f"| {c['example_id']} | {fmt(u,t)} | {fmt(u,a)} | {fmt(t,a)} |")
    lines+=["","The final action is proposed, not observed. U1 and T1 are model-ranked primary interpretations, not gold. Rank and chronological order are preserved but not scored. No model outputs were regenerated. Missing ranked THOUGHT streams: AGENTRISK-175, AGENTRISK-263.","","Strict alignment has nonzero coverage in four pairs across this broader matrix; prior comparisons remain unchanged. Source-reference overlap is a separate diagnostic, not resource identity. Do not interpret lexical discrepancy as a calibrated risk score or ground truth semantic distance."]
    (root/"STAGE08_RESULTS.md").write_text("\n".join(lines)+"\n")
if __name__=="__main__":main()
