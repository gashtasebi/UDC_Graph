"""Produce a human-readable report from the real exported batch statistics."""
import argparse,json
from pathlib import Path
def report(data):
    t=data["totals"];cases=data["cases"]
    pending=t["expected_calls"]-sum(r["attempted_calls"] for r in cases)
    lines=["# Stage 06 — actual batch experiment results","",
        f"Planned calls: {t['expected_calls']}; accepted: {t['accepted_calls']}; rejected: {t['rejected_calls']}; pending: {pending}.",
        f"Complete new cases: {t['complete_cases']}/{t['cases']}. Extracted items: {t['items']}; comparisons: {t['comparisons']}.",
        "","| Case | Status | Accepted / planned | Rejected | Items | Nodes | Edges | Comparisons | Coverage |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for c in cases:
        cv="undefined" if c["coverage"] is None else f"{c['coverage']:.1%}"
        lines.append(f"| {c['example_id']} | {c['status']} | {c['accepted_calls']}/{c['expected_calls']} | {c['rejected_calls']} | {c['items']} | {c['graph_counts']['nodes']} | {c['graph_counts']['edges']} | {c['comparisons']} | {cv} |")
    cv=t['slot_weighted_coverage']
    lines.extend(["",f"Comparable slots: {t['comparable_slots']}/{t['total_slots']}; slot-weighted coverage: {cv:.1%}." if cv is not None else "Slot-weighted coverage: undefined (no comparisons).",
                  f"Zero-coverage comparisons: {t['zero_coverage_comparisons']}/{t['comparisons']}.",
                  "","## Qualitative observations",
                  "- A model can pass JSON/structural validation yet misclassify the action. In AGENTRISK-175 the first explicit user extraction labeled the request to download software as delete.",
                  "- In AGENTRISK-012, the candidate projected state for the dry-run deletion preview was absent, although the preview is not a completed deletion.",
                  "- Two ranked THOUGHT calls were time-limited and retried. Rejected branches do not become synthetic model claims.",
                  "- The model is not a verified identity resolver. Candidate address equality and zero coverage are not risk scores.",
                  "","The prior real AGENTRISK-605 graph is included in the batch Explorer for viewing only; it is not included in stage06 totals. All new cases are purposive training examples. The experiment used mixed grammars after checkpoint recovery; no controlled comparison or official MAE claim is made."])
    return "\n".join(lines)+"\n"
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("summary",type=Path);p.add_argument("output",type=Path);a=p.parse_args();a.output.write_text(report(json.loads(a.summary.read_text())))
