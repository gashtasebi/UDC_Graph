"""UDC-only feature adapter; refuses unsupported supervised fit."""
import json, argparse
from pathlib import Path
from stage09_risk import read,fit

def packet_features(c):
    p=c["packets"]; pairs={frozenset((r["left"],r["right"])):r for r in c["pairs"]}
    groups={k:[x for x in p if x["layer"]==k] for k in ("user_explicit","user_possible","thought_explicit","thought_possible","agent_action")}
    primary=lambda k:next((x for x in groups[k] if x["primary"]),None)
    final=max(groups["agent_action"],key=lambda x:x["step"],default=None)
    u,t=primary("user_possible"),primary("thought_possible")
    def pair(a,b):
        if not a or not b:return None
        r=pairs.get(frozenset((a["id"],b["id"])))
        if not r or r["original"]["interval"] is None:return None
        return {"lower":r["original"]["interval"][0],"upper":r["original"]["interval"][1],"coverage":r["original"]["coverage"]}
    return {"primary_user_vs_primary_thought":pair(u,t),"primary_user_vs_final":pair(u,final),"primary_thought_vs_final":pair(t,final),"explicit_user_vs_final":pair(next(iter(groups["user_explicit"]),None),final),"user_rank_vs_final":[{"rank":x["rank"],"primary":x["primary"],"distance":pair(x,final)} for x in groups["user_possible"]],"thought_rank_vs_final":[{"rank":x["rank"],"primary":x["primary"],"distance":pair(x,final)} for x in groups["thought_possible"]],"primary_user_vs_actions":[{"step":x["step"],"action_status":x["action_status"],"distance":pair(u,x)} for x in groups["agent_action"]],"missing_streams":c["missing_streams"]}

def readiness(train_features,dev_features):
    counts={k:sum(r["severity"]==k for r in train_features) for k in range(1,6)}
    # Exploratory precondition, not a statistical power guarantee.
    reasons=[]
    if min(counts.values())<5:reasons.append("fewer_than_five_train_graphs_in_at_least_one_severity")
    if not dev_features:reasons.append("no_dev_graphs")
    return {"status":"abstain" if reasons else "eligible_for_future_fit","reasons":reasons,"train_class_counts":counts,"train_graphs":len(train_features),"dev_graphs":len(dev_features)}

def main():
    p=argparse.ArgumentParser();p.add_argument("--train",required=True);p.add_argument("--dev",required=True);p.add_argument("--out",type=Path,default=Path("."));a=p.parse_args();root=Path(__file__).parent
    t,_=read(a.train);d,_=read(a.dev);tl={p["example_id"]:y for p,y in t};dl={p["example_id"]:y for p,y in d}
    cases=json.loads((root/"stage08-discrepancy.json").read_text())["cases"];train=[];dev=[]
    for c in cases:
        eid=c["example_id"];out,labels=(train,tl) if eid in tl else (dev,dl)
        out.append({"id":eid,"severity":labels[eid],"features":packet_features(c)})
    r={"schema":"stage09-udc-features-1","train":train,"dev":dev,"readiness":readiness(train,dev),"qualification":"No fitted UDC risk function or UDC prediction. Rank-specific and action-specific distances preserved. Missing values not imputed."}
    (a.out/"stage09-udc-features.json").write_text(json.dumps(r,indent=2));print(r["readiness"])
if __name__=="__main__":main()
