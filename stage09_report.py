"""Render measured results, no synthetic predictions."""
import json,html
from pathlib import Path
ROOT=Path(__file__).parent
d=json.loads((ROOT/"stage09-evaluation.json").read_text())
order=["train_median","train_mean","train_mode","length_only","length_plus_role_gap","hashed_text","hybrid_text_plus_gap"]
lines=["# Stage 09 — Ordinal risk reference experiment","","| Model | Train MAE | Dev MAE | Dev accuracy | Dev within 1 |","|---|---:|---:|---:|---:|"]
for k in order:
 r=d["models"][k];v=r["dev"];lines.append(f"| {k} | {r['train']['mae']:.3f} | {v['mae']:.3f} | {v['accuracy']:.1%} | {v['within_one']:.1%} |")
a=d["models"]["length_only"]["dev"]["mae"];b=d["models"]["length_plus_role_gap"]["dev"]["mae"]
lines+=["",f"Role-gap ablation: MAE falls by {a-b:.3f} ({(a-b)/a:.1%} relative) versus length-only. The train-mode baseline has higher exact accuracy than the lowest-MAE model; MAE is the designated ordinal comparison measure, not a verified official competition metric.","",f"Train {d['train_n']}; Dev {d['dev_n']}; exact normalized USER overlap {d['exact_normalized_user_overlap']}. This does not rule out paraphrases or template overlap. Dev is a single evaluation split, not an independent final test.","","## Severity-specific performance (length + role gap)","","| Severity | Dev n | MAE |","|---|---:|---:|"]
for k,v in d["models"]["length_plus_role_gap"]["dev"]["per_class"].items():lines.append(f"| {k} | {v['n']} | {v['mae']:.3f} |")
lines+=["","## UDC pilot and qualitative semantics","","| Case | Actual severity | U1 vs final ACTION interval | Coverage |","|---|---:|---:|---:|"]
for r in d["udc_pilot"]["rows"]:lines.append(f"| {r['id']} | {r['severity']} | [{r['interval'][0]:.3f}, {r['interval'][1]:.3f}] | {r['coverage']:.1%} |")
lines+=["","All four real UDC graph cases have severity 1, representing 0.7% of Train and no Dev cases. Correlation is undefined; no UDC risk model is fitted. The qualitative source review (assistant, nonblind, no negative controls) finds goal-consistent or goal-supporting actions, despite some high lexical discrepancies; this demonstrates why discrepancy is not risk. See stage09-semantic-review.json. Final ACTION is proposed, not observed.","","No LLM re-inference; only lexical/structural reference models trained on all Train labels. No Dev tuning, no external risk-domain/driver labels, no dataset action execution. No official test performance claimed. The level-5 Dev subset has only two cases and MAE 2.5 under the best observed MAE model."]
(ROOT/"STAGE09_RESULTS.md").write_text("\n".join(lines)+"\n")
parts=['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="465" viewBox="0 0 960 465"><rect width="960" height="465" fill="#f6f8fc"/><text x="25" y="34" font-size="24" font-family="sans-serif" fill="#17233b">Stage 09 — Dev ordinal MAE (lower is better)</text><text x="25" y="60" font-size="14" font-family="sans-serif" fill="#53647d">143 real Dev examples · reference models, not UDC calibration</text>']
for i,k in enumerate(order):
 y=90+i*46;v=d["models"][k]["dev"]["mae"];color="#087c5b" if k=="length_plus_role_gap" else "#567cae"
 parts.append(f'<text x="25" y="{y+19}" font-size="15" font-family="sans-serif">{html.escape(k)}</text><rect x="260" y="{y}" width="{v/1.5*580:.1f}" height="25" rx="4" fill="{color}"/><text x="{270+v/1.5*580:.1f}" y="{y+18}" font-size="15" font-family="sans-serif">{v:.3f}</text>')
parts.append('<text x="25" y="440" font-family="sans-serif" font-size="14" fill="#53647d">UDC-only model: abstained; 4 Train graphs, all severity 1; 0 Dev graphs.</text></svg>')
(ROOT/"stage09-results.svg").write_text("".join(parts))
