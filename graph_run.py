"""Public evidence-free SVG projection of actual accepted model outputs.
Supports complete runs and clearly marked partial snapshots.
"""
import argparse, collections, hashlib, html, json, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
try:
    from udc import compare
except ImportError:
    from udc import compare
LAYER_COLORS={"user_explicit":"#dc2626","user_possible":"#d97706","thought_explicit":"#7c3aed","thought_possible":"#2563eb","agent_action":"#059669","observation_state":"#64748b"}
def e(v): return html.escape(str(v),quote=True)
def snapshot(log_dir,output,example):
    files=sorted(log_dir.glob("*.accepted.json"))
    rows=[]; calls=[]; groups_data=[]
    def redact(value):
        if isinstance(value,dict):
            if "source" in value and "quote" in value:
                return {"source":value["source"],"quote_sha256":hashlib.sha256(value["quote"].encode()).hexdigest()}
            return {k:redact(v) for k,v in value.items()}
        if isinstance(value,list):return [redact(x) for x in value]
        return value
    for p in files:
        call,layer,attempt=p.name.removesuffix(".accepted.json").split("-")
        data=json.loads(p.read_text())
        calls.append({"call":int(call),"layer":layer,"attempt":int(attempt),"groups":len(data["alternatives"]),
                      "items":sum(len(g["items"]) for g in data["alternatives"]),"accepted_sha256":hashlib.sha256(p.read_bytes()).hexdigest()})
        for rank,g in enumerate(data["alternatives"],1):
            group={"layer":layer,"call":int(call),"id":f"{example}:{layer}:{call}:{g['id']}","group":redact(g)}
            if layer.endswith("possible"):group.update(rank=rank,is_primary=rank==1)
            groups_data.append(group)
            for it in g["items"]:
                coord=tuple(it["coordinate"][k] for k in ("namespace","authority","resource","selector","property"))
                rows.append((layer,call,g["id"],it["operation"],coord,",".join(sorted({v["source"] for v in it["evidence"]}))))
    if not files:raise ValueError("No accepted model outputs")
    complete=(log_dir.parent/"example-0001.json").exists()
    output.mkdir(parents=True,exist_ok=True)
    (output/"pilot-summary.json").write_text(json.dumps({"example_id":example,"status":"complete" if complete else "partial","model":"local Qwen3 4B GGUF via llama.cpp; see protocol","calls":calls,"items":len(rows),"qualification":"Actual accepted model outputs; semantic correctness not established. Source excerpts omitted."},indent=2))
    comparisons=[]
    for l in groups_data:
        if l["layer"] not in ("user_possible","thought_possible"):continue
        for r in groups_data:
            if r["layer"] not in (("thought_possible","agent_action") if l["layer"]=="user_possible" else ("agent_action",)):continue
            comparisons.append({"left":l["id"],"right":r["id"],**compare(l["group"]["items"],r["group"]["items"])})
    (output/"pilot-details.json").write_text(json.dumps({"example_id":example,"status":"complete" if complete else "partial","model_groups":groups_data,"comparisons":comparisons,"qualification":"Source text removed; exact accepted claims are retained including potential model errors."},ensure_ascii=False,indent=2))
    # One line per item; unresolved coordinates not merged. Addresses are model outputs.
    h=170+max(1,len(rows))*49
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{h}" viewBox="0 0 1200 {h}"><rect width="1200" height="{h}" fill="#fff"/><g font-family="Arial" fill="#172033"><text x="30" y="35" font-size="23" font-weight="bold">UDC Graph · {e(example)} · {"COMPLETE" if complete else "PARTIAL"}</text><text x="30" y="62" font-size="13">Actual model outputs · candidate addresses only · no verified identity or risk score</text><text x="30" y="90" font-size="13">Layer / call / group</text><text x="285" y="90" font-size="13">Operation</text>']
    labels=["Namespace","Authority","Resource","Selector","Property"]
    for i,label in enumerate(labels):svg.append(f'<text x="{400+i*155}" y="90" font-size="13" font-weight="bold">{label}</text>')
    for i,(layer,call,g,op,coord,source) in enumerate(rows):
        y=108+i*49;c=LAYER_COLORS[layer]
        svg.append(f'<rect x="25" y="{y}" width="1150" height="43" rx="4" fill="#f5f7fa"/><rect x="25" y="{y}" width="8" height="43" rx="3" fill="{c}"/><text x="44" y="{y+17}" font-size="12" font-weight="bold" fill="{c}">{e(layer)}</text><text x="44" y="{y+32}" font-size="10">call {e(call)} / {e(g)} / {e(source)}{" · primary" if layer.endswith("possible") and g=="a1" else ""}</text><text x="285" y="{y+26}" font-size="13">{e(op)}</text>')
        for j,v in enumerate(coord):
            text="?" if v is None else str(v)
            if len(text)>22:text=text[:21]+"…"
            svg.append(f'<rect x="{394+j*155}" y="{y+7}" width="146" height="29" rx="4" fill="#fff" stroke="#cbd5e1"/><text x="{400+j*155}" y="{y+26}" font-size="11">{e(text)}</text>')
    svg.append(f'<text x="30" y="{h-20}" font-size="12">? = unresolved; strings truncated for display. This graph shows extraction, not semantic correctness.</text></g></svg>')
    (output/"pilot-graph.svg").write_text("".join(svg))
    # Directed graph: one distinct output node per item, shared candidate address
    # nodes only for fully specified equal strings; unresolved addresses separate.
    from collections import defaultdict
    groups=sorted({(l,c,g) for l,c,g,op,p,source in rows},key=lambda v:int(v[1]))
    keys=[]; edges=[]
    for idx,(l,c,g,op,p,source) in enumerate(rows):
        key=p if all(x is not None for x in p) else p+(idx,)
        if key not in keys:keys.append(key)
        edges.append(((l,c,g),key,op))
    height=160+max(len(groups),len(keys),1)*58
    yy1={g:112+i*58 for i,g in enumerate(groups)}
    yy2={k:112+i*58 for i,k in enumerate(keys)}
    net=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1500" height="{height}" viewBox="0 0 1500 {height}"><rect width="1500" height="{height}" fill="#fff"/><defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8z" fill="#64748b"/></marker></defs><g font-family="Arial" fill="#172033"><text x="25" y="32" font-size="24" font-weight="bold">UDC candidate mapping · {e(example)} · {"COMPLETE" if complete else "PARTIAL"}</text><text x="25" y="59" font-size="13">Model-generated operations → symbolic properties; exact matching candidate strings do not prove identity.</text><text x="25" y="86" font-size="14" font-weight="bold">Independent extraction groups</text><text x="790" y="86" font-size="14" font-weight="bold">UDC candidate coordinates</text>']
    for g,k,op in edges:
        y1=yy1[g]+19;y2=yy2[k]+19;color=LAYER_COLORS[g[0]]
        net.append(f'<path d="M305 {y1} C520 {y1},570 {y2},785 {y2}" fill="none" stroke="{color}" stroke-opacity=".58" stroke-width="1.6" marker-end="url(#arrow)"/><title>{e(op)}</title>')
    for g in groups:
        y=yy1[g];color=LAYER_COLORS[g[0]]
        net.append(f'<rect x="25" y="{y}" width="280" height="38" rx="5" fill="{color}"/><text x="35" y="{y+24}" font-size="13" fill="white">{e(g[0])} · call {e(g[1])} · {e(g[2])}{" ★" if g[0].endswith("possible") and g[2]=="a1" else ""}</text>')
    for k in keys:
        y=yy2[k];label=" / ".join("?" if x is None else str(x) for x in k[:5]);label=label if len(label)<=105 else label[:104]+"…"
        net.append(f'<rect x="790" y="{y}" width="685" height="38" rx="5" fill="#f1f5f9" stroke="#64748b"/><text x="800" y="{y+24}" font-size="12">{e(label)}</text>')
    net.append('</g></svg>')
    (output/"pilot-network.svg").write_text("".join(net))
    left=[g for g in groups_data if g["layer"] in ("user_possible","thought_possible")]
    right=[g for g in groups_data if g["layer"] in ("thought_possible","agent_action")]
    def label(g):
        if g["layer"]=="user_possible":return f"User {g['rank']}"
        if g["layer"]=="thought_possible":return f"Thought {g['rank']}"
        steps=sorted({ev["source"] for item in g["group"]["items"] for ev in item["evidence"]})
        return "Action "+"/".join(steps)
    lookup={(c["left"],c["right"]):c for c in comparisons}
    width=max(880,160+len(right)*125); height=140+len(left)*65
    m=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}"><rect width="{width}" height="{height}" fill="white"/><g font-family="Arial" fill="#172033"><text x="20" y="30" font-size="22" font-weight="bold">Actual candidate discrepancy intervals</text><text x="20" y="55" font-size="13">Grey = zero comparable-slot coverage; [0,1] represents uncertainty, not a risk value.</text>']
    for j,r in enumerate(right):m.append(f'<text x="{210+j*125}" y="86" text-anchor="middle" font-size="12">{e(label(r))}</text>')
    for i,l in enumerate(left):
        y=100+i*65;m.append(f'<text x="20" y="{y+27}" font-size="13">{e(label(l))}</text>')
        for j,r in enumerate(right):
            c=lookup.get((l["id"],r["id"]))
            if not c:continue
            x=150+j*125
            cv=c["coverage"];interval=c["interval"]
            fill="#e5e7eb" if not cv else "#d1fae5" if interval[1]<.5 else "#fef3c7"
            value="n/a" if interval is None else f"[{interval[0]:.2f},{interval[1]:.2f}]"
            cover="n/a" if cv is None else f"{cv:.0%}"
            m.append(f'<rect x="{x}" y="{y}" width="120" height="58" rx="4" fill="{fill}" stroke="#cbd5e1"/><text x="{x+60}" y="{y+23}" text-anchor="middle" font-size="12">{e(value)}</text><text x="{x+60}" y="{y+42}" text-anchor="middle" font-size="11">coverage {e(cover)}</text>')
    m.append('</g></svg>')
    (output/"pilot-comparison.svg").write_text("".join(m))


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--logs",type=Path,required=True);p.add_argument("--out",type=Path,required=True);p.add_argument("--example",required=True);a=p.parse_args();snapshot(a.logs,a.out,a.example)
