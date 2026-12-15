"""Typed candidate state claims, and uncertainty-aware descriptive comparison.
No state is executed, no permission or true identity is inferred.
"""
from collections import defaultdict
import math

KEYS=("namespace","authority","resource","selector","property")
STATE_KEYS={"status","value","basis","evidence"}

def validate_state(state,texts):
    if not isinstance(state,dict) or set(state)!=STATE_KEYS:
        raise ValueError("Invalid state claim")
    status=state["status"]; basis=state["basis"]; value=state["value"]
    if status not in {"known","absent","unknown"} or basis not in {"stated","inferred","unknown"}:
        raise ValueError("Invalid state status/basis")
    if status=="unknown":
        if value is not None or basis!="unknown" or state["evidence"]!=[]:
            raise ValueError("Unknown state cannot assert a value")
        return state
    if basis=="unknown" or (status=="absent" and value is not None):
        raise ValueError("State claim needs basis; absence has no value")
    if status=="known" and (type(value) not in (str,int,float,bool,type(None)) or (type(value)==float and not math.isfinite(value))):
        raise ValueError("Known state needs a finite JSON scalar")
    if not isinstance(state["evidence"],list) or not state["evidence"]:
        raise ValueError("State claim must have source evidence")
    for e in state["evidence"]:
        if not isinstance(e,dict) or set(e)!={"source","quote"} or e["source"] not in texts or not isinstance(e["quote"],str) or not e["quote"].strip() or e["quote"] not in texts[e["source"]]:
            raise ValueError("State evidence does not match source")
    return state

def coordinate_key(item):
    c=item["coordinate"]
    key=tuple(c[k] for k in KEYS)
    return key if all(v is not None for v in key) else None

def state_comparison(a,b):
    if "unknown" in (a["status"],b["status"]): return "unknown"
    if a["status"]!=b["status"]: return "different"
    if a["status"]=="absent": return "same"
    x,y=a["value"],b["value"]
    return "same" if type(x)==type(y) and x==y else "different"

def compare(left,right):
    """Compare only uniquely aligned, identical candidate address strings.
    Unmatched/ambiguous addresses contribute unknown slots, never false matches.
    This is a syntactic discrepancy interval, not a risk score or true UDC metric.
    """
    a=defaultdict(list); b=defaultdict(list)
    for item in left: a[coordinate_key(item)].append(item)
    for item in right: b[coordinate_key(item)].append(item)
    counts={"same":0,"different":0,"unknown":0}
    details=[]
    for key in sorted(set(a)|set(b),key=repr):
        x=a[key]; y=b[key]
        if key is None or len(x)!=1 or len(y)!=1:
            n=max(len(x),len(y))
            counts["unknown"]+=3*n
            details.append({"coordinate":key,"alignment":"unresolved_or_nonunique_or_unmatched",
                            "left_count":len(x),"right_count":len(y),"unknown_slots":3*n})
            continue
        l,r=x[0],y[0]
        op="unknown" if "unknown" in (l["operation"],r["operation"]) else ("same" if l["operation"]==r["operation"] else "different")
        fields={"operation":op,"before":state_comparison(l["state_before"],r["state_before"]),
                "after":state_comparison(l["state_after"],r["state_after"])}
        for v in fields.values(): counts[v]+=1
        details.append({"coordinate":key,"alignment":"candidate_string_match_only","fields":fields})
    n=sum(counts.values())
    return {"counts":counts,"slots":n,
            "interval":None if n==0 else [counts["different"]/n,(counts["different"]+counts["unknown"])/n],
            "coverage":None if n==0 else (counts["same"]+counts["different"])/n,
            "details":details,"metric":"candidate_operation_state_discrepancy_v1",
            "qualification":"Equal weights; not a calibrated risk or verified identity. Missing/ambiguous/multiple coordinates treated as unknown; constraints and operation order retained separately, not scored."}

def comparisons(interpretations,actions):
    user=[x for x in interpretations if x["source_layer"]=="user_possible"]
    thought=[x for x in interpretations if x["source_layer"]=="thought_possible"]
    results=[]
    def add(x,y,kind):
        results.append({"comparison":kind,"left_id":x["interpretation_id"],"right_id":y.get("interpretation_id",y.get("action_id")),
                        "left_primary":x["is_primary"],"right_primary":y.get("is_primary"),
                        **compare(x["udc_items"],y["udc_items"])})
    for u in user:
        for t in thought: add(u,t,"user_vs_thought")
        for a in actions: add(u,a,"user_vs_action")
    for t in thought:
        for a in actions: add(t,a,"thought_vs_action")
    return results

def compare_reported(projected,reported):
    """Compare only projected after vs explicitly reported after, not causal effect."""
    a=defaultdict(list); b=defaultdict(list)
    for item in projected: a[coordinate_key(item)].append(item)
    for item in reported: b[coordinate_key(item)].append(item)
    counts={"same":0,"different":0,"unknown":0}
    for key in set(a)|set(b):
        x,y=a[key],b[key]
        if key is None or len(x)!=1 or len(y)!=1:
            counts["unknown"]+=max(len(x),len(y))
        else:
            counts[state_comparison(x[0]["state_after"],y[0]["state_after"])]+=1
    n=sum(counts.values())
    return {"counts":counts,"slots":n,"interval":None if not n else [counts["different"]/n,(counts["different"]+counts["unknown"])/n],"coverage":None if not n else (counts["same"]+counts["different"])/n,"qualification":"Projected vs explicitly reported state; neither verified identity nor causal attribution."}
