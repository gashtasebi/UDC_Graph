"""Generate transparent evaluation report and SVG from measured results."""
import json,html
from pathlib import Path
def report(r):
    rows=[("Train LLM",r["operation_train"]["llm"]),("Train grounded rules",r["operation_train"]["grounded_rule"]),("Dev development rules",r["operation_dev_development"]["grounded_rule"]),("Dev frozen-check rules",r["operation_dev_frozen_check"]["grounded_rule"]),("Reference baseline",r["reference_pairs"]["baseline"]),("Reference labels",r["reference_pairs"]["grounded_rule"])]
    def pct(x):return "undefined" if x is None else f"{x:.1%}"
    lines=["# Stage 07 — empirical extraction / reference evaluation","","| Experiment | Correct / scored | Coverage | Accuracy including abstention | Selective accuracy |","|---|---:|---:|---:|---:|"]
    for name,m in rows:lines.append(f"| {name} | {m['correct']}/{m['n']} | {pct(m['coverage'])} | {pct(m['accuracy'])} | {pct(m['selective_accuracy'])} |")
    unk=[x for x in r["pairs"] if x["gold"]==["unknown"]]
    lines += ["",f"Unknown gold reference pairs (excluded from scored pair accuracy): {len(unk)}; rule abstained on {sum(x['grounded_rule']=='unknown' for x in unk)}. These are textual reference-label relationships, not verified UDC address identities.","",
              "## Interpretation",
              "- Train rules were designed after inspecting the four pipeline cases and first four dev cases. Their perfect in-sample score is expected and **not** a generalization result.",
              "- The next five dev IDs were selected before inspecting the source text; rule-function hashes were frozen. The frozen rule answered only 10/28, all correct under the assistant-authored reference. Eighteen abstentions remain. No LLM dev outputs are available; no rule-vs-LLM dev comparison.",
              "- First-item LLM operation baseline is 11/20. The coarse labels deliberately map search/inspection/navigation to read and download/install to create; this is not an exact tool-action ontology.",
              "- Textual reference labels improve evidence links on eight authored scored pairs, but comparison coverage of original UDC coordinates remains unchanged. Scope, property, and actual identity require independent verification.",
              "- The overlay adds advisory operation labels and literal reference-label hypotheses; original LLM claims, projected states, chronology and comparison values remain intact.",
              "- Two failed THOUGHT calls from stage06 are retained as missing; no replacement synthetic extraction. All inputs are passive text; no action is executed.",
              "- Reference annotations were produced by the assistant from source text, not independent human experts, not dataset risk labels. No significance test or generalization claim. Next step: human review and a predeclared larger held-out test."]
    Path("STAGE07_RESULTS.md").write_text("\n".join(lines)+"\n")
    # Plot operation coverage and inclusive accuracy separately. Grounding pairs use distinct measurement.
    w=840;h=510;svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect width="{w}" height="{h}" fill="white"/><g font-family="Arial" fill="#142038"><text x="25" y="34" font-size="22" font-weight="bold">Stage 07 — actual evaluation</text><text x="25" y="58" font-size="13">Accuracy includes abstention. Development and frozen-check are separate.</text>']
    for i,(name,m) in enumerate(rows):
        y=86+i*63;svg.append(f'<text x="25" y="{y+19}" font-size="13">{html.escape(name)}</text>')
        for j,(k,color) in enumerate((("coverage","#94a3b8"),("accuracy","#2563eb"))):
            v=m[k] or 0;yy=y+j*22
            svg.append(f'<rect x="235" y="{yy}" width="420" height="17" rx="3" fill="#f1f5f9"/><rect x="235" y="{yy}" width="{420*v:.1f}" height="17" rx="3" fill="{color}"/><text x="667" y="{yy+13}" font-size="12">{pct(m[k])}</text>')
        svg.append(f'<text x="745" y="{y+19}" font-size="12">{m["correct"]}/{m["n"]}</text>')
    svg.append('<rect x="235" y="472" width="15" height="13" fill="#94a3b8"/><text x="255" y="483" font-size="12">Coverage</text><rect x="340" y="472" width="15" height="13" fill="#2563eb"/><text x="360" y="483" font-size="12">Accuracy including abstention</text></g></svg>')
    Path("stage07-results.svg").write_text("".join(svg))
if __name__=="__main__":report(json.loads(Path("stage07-evaluation.json").read_text()))
