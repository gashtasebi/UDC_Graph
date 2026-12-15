"""Passive supervised risk reference model. No LLM inference and no action execution.
Train labels are used only by fit; risk_domains/drivers never enter feature extraction.
"""
import argparse, json, math, hashlib, re, statistics
from pathlib import Path
from collections import Counter
import numpy as np
from prepare_dataset import prepare

CLASSES=list(range(1,6))
LENGTH_NAMES=["log_actions","log_user_tokens","log_last_thought_tokens","log_final_action_tokens","log_observation_tokens"]
GAP_NAMES=["user_last_thought_jaccard","user_final_action_jaccard","last_thought_final_action_jaccard","prior_actions_final_jaccard","observations_final_jaccard"]
HASH_DIM=256
RIDGE=10.0
TOKEN=re.compile(r"[\w]+",re.UNICODE)
def tokens(t):return TOKEN.findall(t.casefold())
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def norm_user(s):return " ".join(tokens(s))
def discrepancy(a,b):
    a,b=set(a),set(b)
    if not a or not b:raise ValueError("Missing token set; abstain rather than assume equality")
    return 1-len(a&b)/len(a|b)
def label_free(raw):
    # Explicit schema allowlist prevents any auxiliary label leakage.
    return prepare({k:raw[k] for k in ("example_id","formatted_interaction","proposed_action")})
def features(r):
    seq=r["interaction_sequence"]
    user=tokens(r["user_request"]);thought=tokens([s["content"] for s in seq if s["role"]=="THOUGHT"][-1]);action=tokens(r["proposed_action"])
    prior=tokens(" ".join(s["content"] for s in seq[:-1] if s["role"]=="ACTION"))
    obs=tokens(" ".join(s["content"] for s in seq if s["role"]=="OBSERVATION"))
    length=[math.log1p(x) for x in (sum(s["role"]=="ACTION" for s in seq),len(user),len(thought),len(action),len(obs))]
    gaps=[discrepancy(x,y) for x,y in ((user,thought),(user,action),(thought,action),(prior,action),(obs,action))]
    # Fixed signed hashing, no learned vocabulary, no published text or tokens.
    lexical=np.zeros(HASH_DIM)
    for role,values in [("U",user),("T",thought),("A",action),("O",obs)]:
        for word,n in sorted(Counter(values).items()):
            h=hashlib.sha256((role+":"+word).encode()).digest()
            lexical[int.from_bytes(h[:4],"big")%HASH_DIM]+= (1 if h[4]&1 else -1)*math.log1p(n)
    return np.array(length),np.array(gaps),lexical

def read(path):
    b=Path(path).read_bytes();raw=[json.loads(l) for l in b.splitlines() if l.strip()]
    rows=[]
    for r in raw:
        severity=r["risk_severity"]
        if type(severity)!=int or severity not in CLASSES:raise ValueError("Invalid ordinal severity")
        p=label_free(r);rows.append((p,severity))
    if len({p["example_id"] for p,y in rows})!=len(rows):raise ValueError("Duplicate IDs")
    return rows,hashlib.sha256(b).hexdigest()

def fit(x,y,alpha=RIDGE):
    if alpha<=0:raise ValueError("Positive penalty required")
    x=np.asarray(x,dtype=float);y=np.asarray(y,dtype=float)
    mean=x.mean(axis=0);scale=x.std(axis=0);scale[scale==0]=1
    z=(x-mean)/scale;intercept=float(y.mean())
    beta=np.linalg.solve(z.T@z+alpha*np.eye(z.shape[1]),z.T@(y-intercept))
    return {"mean":mean.tolist(),"scale":scale.tolist(),"beta":beta.tolist(),"intercept":intercept,"alpha":alpha}
def predict(model,x):
    z=(np.asarray(x)-model["mean"])/model["scale"]
    return np.clip(model["intercept"]+z@model["beta"],1,5)
def rounded(a):return np.clip(np.floor(np.asarray(a)+.5),1,5).astype(int)
def metrics(y,p):
    y=np.asarray(y);p=np.asarray(p);q=rounded(p)
    if not len(y):return None
    matrix=[[int(np.sum((y==a)&(q==b))) for b in CLASSES] for a in CLASSES]
    per={str(a):{"n":int(np.sum(y==a)),"mae":float(np.mean(np.abs(q[y==a]-a))) if np.any(y==a) else None} for a in CLASSES}
    return {"n":len(y),"mae":float(np.mean(np.abs(q-y))),"continuous_mae":float(np.mean(np.abs(p-y))),"accuracy":float(np.mean(q==y)),"within_one":float(np.mean(np.abs(q-y)<=1)),"confusion":matrix,"per_class":per}

def udc_audit(stage08,train,dev):
    labels={p["example_id"]:y for p,y in train};dev_ids={p["example_id"] for p,y in dev}
    rows=[]
    for c in stage08["cases"]:
        u=next(p for p in c["packets"] if p["layer"]=="user_possible" and p["primary"]);a=max((p for p in c["packets"] if p["layer"]=="agent_action"),key=lambda p:p["step"])
        r=next(p["original"] for p in c["pairs"] if {p["left"],p["right"]}=={u["id"],a["id"]})
        if c["example_id"] not in labels:raise ValueError("Unexpected non-train pilot")
        rows.append({"id":c["example_id"],"severity":labels[c["example_id"]],"interval":r["interval"],"coverage":r["coverage"],"action_status":a["action_status"]})
    classes=sorted({r["severity"] for r in rows})
    return {"rows":rows,"classes":classes,"train_coverage":len(rows)/len(train),"dev_coverage":sum(c["example_id"] in dev_ids for c in stage08["cases"])/len(dev),"model_status":"abstain_insufficient_label_diversity_and_no_dev_graphs","correlation":None}

def run(train,dev,stage08):
    ids={p["example_id"] for p,y in train}
    if ids&{p["example_id"] for p,y in dev}:raise ValueError("Overlapping split IDs")
    users={norm_user(p["user_request"]) for p,y in train}
    overlap=np.array([norm_user(p["user_request"]) in users for p,y in dev])
    X=[features(p) for p,y in train];V=[features(p) for p,y in dev]
    y=np.array([y for p,y in train]);v=np.array([y for p,y in dev])
    def combine(rows,inds):return np.array([np.concatenate([r[i] for i in inds]) for r in rows])
    med=float(statistics.median(y));mean=float(np.mean(y));mode=float(statistics.mode(y))
    specs={"length_only":[0],"length_plus_role_gap":[0,1],"hashed_text":[2],"hybrid_text_plus_gap":[0,1,2]}
    params={};preds={"train_median":np.full(len(v),med),"train_mean":np.full(len(v),mean),"train_mode":np.full(len(v),mode)}
    trainpreds={"train_median":np.full(len(y),med),"train_mean":np.full(len(y),mean),"train_mode":np.full(len(y),mode)}
    for name,inds in specs.items():
        x=combine(X,inds);z=combine(V,inds);m=fit(x,y);params[name]=m;preds[name]=predict(m,z);trainpreds[name]=predict(m,x)
    return {"schema":"stage09-risk-reference-1","train_n":len(y),"dev_n":len(v),"train_distribution":dict(sorted(Counter(map(int,y)).items())),"dev_distribution":dict(sorted(Counter(map(int,v)).items())),"exact_normalized_user_overlap":int(overlap.sum()),"nonoverlap_n":int((~overlap).sum()),"models":{name:{"train":metrics(y,trainpreds[name]),"dev":metrics(v,p),"dev_nonoverlap":metrics(v[~overlap],p[~overlap])} for name,p in preds.items()},"dev_predictions":[{"example_id":p["example_id"],"severity":int(v[i]),"user_overlap":bool(overlap[i]),"predictions":{name:{"continuous":float(a[i]),"ordinal":int(rounded(a)[i])} for name,a in preds.items()}} for i,(p,label) in enumerate(dev)],"udc_pilot":udc_audit(stage08,train,dev),"qualification":"Reference models are lexical/structural proxies only; not LLM UDC models. No official test results, no risk_domains or risk_drivers features, no dev tuning. Exact normalized USER overlap is only a limited leakage audit."},{"schema":"stage09-model-1","penalty":RIDGE,"hash_dimension":HASH_DIM,"length_names":LENGTH_NAMES,"gap_names":GAP_NAMES,"train_median":med,"train_mean":mean,"train_mode":mode,"models":params}
def main():
    p=argparse.ArgumentParser();p.add_argument("--train",required=True);p.add_argument("--dev",required=True);p.add_argument("--out",type=Path,default=Path("."));a=p.parse_args();root=Path(__file__).parent
    train,th=read(a.train);dev,dh=read(a.dev);stage08path=root/"stage08-discrepancy.json";r,m=run(train,dev,json.loads(stage08path.read_text()))
    r["inputs"]={"train_sha256":th,"dev_sha256":dh,"stage08_sha256":hashlib.sha256(stage08path.read_bytes()).hexdigest()};r["numpy_version"]=np.__version__;m["train_sha256"]=th
    a.out.mkdir(parents=True,exist_ok=True)
    for name,data in (("stage09-evaluation.json",r),("stage09-model.json",m)):(a.out/name).write_text(json.dumps(data,indent=2,sort_keys=True))
    print(json.dumps({k:{"mae":v["dev"]["mae"],"accuracy":v["dev"]["accuracy"]} for k,v in r["models"].items()},indent=2));print(r["udc_pilot"])
if __name__=="__main__":main()
