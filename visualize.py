"""Shared categorical UDC projection: resource address × property, five layers."""
import html
import json
from pipeline import COORD

def esc(x): return html.escape(str(x),quote=True)
def render(result):
    layers=result["layers"]; rows=[]; coords=set()
    for layer, content in layers.items():
        for group in content["alternatives"]:
            for item in group["items"]:
                for kind,c in [("target",item["coordinate"])]+[("read",c) for c in item["read_coordinates"]]+[("write",c) for c in item["write_coordinates"]]:
                    key=tuple(c[k] for k in COORD)
                    # Unresolved references must not be asserted equal.
                    resolved=all(v is not None for v in key)
                    display=key if resolved else key+(layer,group["id"],len(rows))
                    coords.add(display)
                    rows.append((layer,group["id"],kind,display,item))
    def sortkey(t): return repr(t)
    addresses=sorted({c[:4]+c[5:] for c in coords},key=sortkey)
    props=sorted({c[4] for c in coords},key=sortkey)
    parts=['<!doctype html><html lang="en"><meta charset="utf-8"><title>SEMORA UDC</title><style>body{font:15px system-ui;background:#f5f7fa;color:#192334;margin:30px}table{border-collapse:collapse;background:white}th,td{border:1px solid #d5dce5;padding:9px;text-align:left;vertical-align:top}caption{text-align:left;font-weight:bold}button{border:0;border-radius:5px;color:white;padding:6px;margin:2px;cursor:pointer}details{margin:12px 0}pre{white-space:pre-wrap;overflow-wrap:anywhere}.scroll{overflow:auto}small{color:#526071}</style>']
    parts.append(f'<h1>SEMORA · UDC projection</h1><p>Example {esc(result["example_id"])} · Model {esc(result["model"])}</p><p>Shared symbolic five-part addressing. Columns: namespace / authority / resource / selector. Rows: property. Unknown references remain separate. Coincident candidates are not proof of identity. Earlier ACTION steps are recorded; their effects are not verified. Final action is proposed, not executed.</p>')
    groups={(layer,g["id"]):g for layer,content in layers.items() for g in content["alternatives"]}
    def marker(layer,g):
        group=groups[(layer,g)]
        if layer=="agent_action":
            return f"ACTION {group['action_order']} (step {group['dataset_step']})"+(" · FINAL PROPOSED" if group["status"]=="proposed_not_observed" else " · RECORDED")
        return (f"★ PRIMARY · #1" if group.get("is_primary") else f"#{group['rank']}") if "rank" in group else g
    parts.append('<h2>Ranked interpretations</h2><p>Rank 1 = primary reading; higher ranks = increasingly distant model-estimated readings. Rank is not a probability or UDC distance.</p>')
    for layer in ("user_possible","thought_possible"):
        parts.append(f'<section class="{layer}"><h3 style="color:{layers[layer]["color"]}">{esc(layers[layer]["label"])}</h3><ol>')
        for group in layers[layer]["alternatives"]:
            parts.append(f'<li><strong>{esc(marker(layer,group["id"]))}</strong> — {esc(group["interpretation"])}<br><small>{esc(group["ordering_reason"])} · {esc(group["interpretation_id"])}</small></li>')
        parts.append('</ol></section>')
    parts.append('<section class="agent_action"><h2 style="color:#059669">Agent ACTION trajectory</h2><ol>')
    for action in result["udc_actions"]:
        label="FINAL PROPOSED" if action["status"]=="proposed_not_observed" else "RECORDED PRIOR ACTION"
        parts.append(f'<li><strong style="color:#059669">ACTION {action["action_order"]} · step {action["dataset_step"]} · {label}</strong><p>{esc(action["source"]["text"])}</p><small>{esc(action["action_id"])} · UDC items: {len(action["udc_items"])} · Effects not verified</small></li>')
        if action["recorded_observation"]:
            parts.append(f'<li><details><summary>Reported observation (not verified)</summary><pre>{esc(json.dumps({"observation":action["recorded_observation"],"reported_udc_items":action["reported_udc_items"],"projected_vs_reported":action["projected_vs_reported"]},ensure_ascii=False,indent=2))}</pre></details></li>')
    parts.append('</ol></section>')
    for layer,c in layers.items():
        parts.append(f'<label style="color:{esc(c["color"])}"><input type="checkbox" checked onchange="document.querySelectorAll(\'.{layer}\').forEach(e=>e.hidden=!this.checked)">{esc(c["label"])}</label> &nbsp;')
    parts.append('<div class="scroll"><table><caption>Common UDC coordinate system (categorical projection)</caption><tr><th>Property ↓ / address →</th>')
    for a in addresses:
        parts.append('<th>'+esc(" / ".join(v if v is not None else "?" for v in a[:4]))+('<br><small>unresolved '+esc(a[4:])+'</small>' if len(a)>4 else '')+'</th>')
    parts.append('</tr>')
    for p in props:
        parts.append('<tr><th>'+esc(p if p is not None else "?")+'</th>')
        for a in addresses:
            parts.append('<td>')
            for i,(layer,g,k,c,item) in enumerate(rows):
                if c[:4]+c[5:]==a and c[4]==p:
                    parts.append(f'<button class="{layer}" style="background:{layers[layer]["color"]}" onclick="document.getElementById(\'d{i}\').open=true;document.getElementById(\'d{i}\').scrollIntoView()">{esc(marker(layer,g))} · {esc(k)} · {esc(item["operation"])}</button>')
            parts.append('</td>')
        parts.append('</tr>')
    parts.append('</table></div><h2>Candidate state and operation discrepancies</h2><p>Lower–upper bound over operation, before and after slots; unknowns widen the interval. This is a descriptive comparison, not a risk score. Identical candidate address strings do not establish resource identity.</p><div class="scroll"><table><tr><th>Comparison</th><th>Left → Right</th><th>Difference interval</th><th>Coverage</th></tr>')
    for c in result["udc_comparisons"]:
        interval=c["interval"]
        bound="n/a" if interval is None else f"{interval[0]:.2f} – {interval[1]:.2f}"
        coverage="n/a" if c["coverage"] is None else f"{c['coverage']:.0%}"
        parts.append(f'<tr><td>{esc(c["comparison"])}</td><td>{esc(c["left_id"])} → {esc(c["right_id"])}</td><td>{esc(bound)}</td><td>{esc(coverage)}</td></tr>')
    parts.append('</table></div><h2>Evidence and alternatives</h2>')
    for i,(layer,g,k,c,item) in enumerate(rows):
        parts.append(f'<details id="d{i}" class="{layer}"><summary style="color:{layers[layer]["color"]}">{esc(layers[layer]["label"])} · {esc(marker(layer,g))} · {esc(k)}</summary><pre>{esc(json.dumps({"interpretation":{k:v for k,v in groups[(layer,g)].items() if k!="items"},"item":item,"sources":groups[(layer,g)].get("sources",layers[layer]["sources"])},ensure_ascii=False,indent=2))}</pre></details>')
    if not rows: parts.append('<p>No supported operations extracted.</p>')
    parts.append('</html>')
    return ''.join(parts)
