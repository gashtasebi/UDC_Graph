"""Run preselected real cases, preserving failures and independent branch results."""
import argparse,concurrent.futures,json,hashlib,re,subprocess
from pathlib import Path
from pipeline import inputs,validate
from event_llm import EventLLM

DEFAULT_CASES=["AGENTRISK-263","AGENTRISK-012","AGENTRISK-175"]
def write(path,value):
    tmp=path.with_suffix(path.suffix+".tmp");tmp.write_text(json.dumps(value,ensure_ascii=False,indent=2));tmp.replace(path)
def invoke(case,root,model,exe,threads,budget,resume=False):
    eid=case["example_id"]; dest=root/eid;dest.mkdir(parents=True,exist_ok=resume)
    llm=EventLLM(model,exe,threads,dest/"logs",budget)
    mapping=inputs(case); seq=case["interaction_sequence"]; tasks=[]
    for layer in ("user_explicit","user_possible","thought_explicit","thought_possible"):tasks.append((layer,mapping[layer]))
    for x in mapping["agent_action"]:
        tasks.append(("agent_action",[x]))
        n=int(x["source"][1:]);obs=next((s for s in seq if s["step"]==n+1 and s["role"]=="OBSERVATION"),None)
        if obs:tasks.append(("observation_state",[{"source":f"s{obs['step']}","text":obs["content"]}]))
    write(dest/"case-plan.json",{"expected_calls":len(tasks),"task_sources":[{"layer":l,"source_ids":[s["source"] for s in src]} for l,src in tasks],"final_action_source":mapping["agent_action"][-1]["source"]})
    outcomes=[]
    previous=json.loads((dest/"outcomes.json").read_text()) if resume and (dest/"outcomes.json").exists() else []
    for index,(layer,sources) in enumerate(tasks,1):
        checkpoint=sorted((dest/"logs").glob(f"{index:03d}-{layer}-*.accepted.json")) if resume else []
        if checkpoint:
            validate(json.loads(checkpoint[-1].read_text()),sources,layer)
            llm.calls=index
            status="accepted"
            outcomes.append({"layer":layer,"source_ids":[s["source"] for s in sources],"status":status})
            write(dest/"outcomes.json",outcomes);continue
        if index<=len(previous) and previous[index-1]["status"]=="rejected":
            llm.calls=index;outcomes.append(previous[index-1]);write(dest/"outcomes.json",outcomes);continue
        llm.calls=index-1
        try:llm(layer,sources);status="accepted"
        except Exception as e:status="rejected";print(eid,layer,type(e).__name__,flush=True)
        outcomes.append({"layer":layer,"source_ids":[s["source"] for s in sources],"status":status})
        write(dest/"outcomes.json",outcomes)
    return {"example_id":eid,"expected_calls":len(tasks),"accepted_calls":sum(x["status"]=="accepted" for x in outcomes),"outcomes":outcomes}
def main():
    p=argparse.ArgumentParser();p.add_argument("--input",type=Path,required=True);p.add_argument("--output",type=Path,required=True);p.add_argument("--gguf",type=Path,required=True);p.add_argument("--executable",default="llama-completion");p.add_argument("--threads",type=int,default=2);p.add_argument("--workers",type=int,default=3);p.add_argument("--budget",type=int,default=1400);p.add_argument("--cases",nargs="+",default=DEFAULT_CASES);p.add_argument("--resume",action="store_true");a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=a.resume)
    d={x["example_id"]:x for x in map(json.loads,a.input.open())}
    if len(set(a.cases))!=len(a.cases) or any(not re.fullmatch(r"AGENTRISK-\d+",i) for i in a.cases):p.error("Unique AgentRisk example IDs required")
    cases=[d[i] for i in a.cases]
    plan={"cases":a.cases,"model":a.gguf.name,"threads":a.threads,"workers":a.workers,"token_budget":a.budget,"observation_budget":550,"seed":42,"temperature":0,"llama_cpp_version":subprocess.run([a.executable,"--version"],capture_output=True,text=True,timeout=10).stdout.strip(),"selection":"purposive short 12-step train cases: search, deletion, software download; not representative","input_sha256":hashlib.sha256(a.input.read_bytes()).hexdigest()}
    if a.resume:
        prior=json.loads((a.output/"plan.json").read_text())
        if any(prior[k]!=plan[k] for k in ("cases","model","threads","workers","token_budget","input_sha256")):p.error("Resume requires same source, model, cases and config")
    else:write(a.output/"plan.json",plan)
    with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as ex:
        futures=[ex.submit(invoke,c,a.output,a.gguf,a.executable,a.threads,a.budget,a.resume) for c in cases]
        results=[f.result() for f in futures]
    write(a.output/"run-summary.json",results)
if __name__=="__main__":main()
