import argparse
import json
from pathlib import Path
from pipeline import Ollama, run
from visualize import render

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--model",default="qwen3:4b")
    p.add_argument("--gguf",type=Path,help="Offline Qwen3 GGUF via llama.cpp")
    p.add_argument("--llama-executable",default="llama-completion")
    p.add_argument("--threads",type=int,default=6)
    p.add_argument("--resume",action="store_true",help="Reuse accepted local GGUF checkpoints in output directory")
    p.add_argument("--limit",type=int,default=1)
    p.add_argument("--example-id")
    args=p.parse_args()
    if args.limit<1: p.error("--limit must be positive")
    args.output.mkdir(parents=True,exist_ok=True)
    count=0
    for line in args.input.open(encoding="utf-8"):
        if not line.strip(): continue
        record=json.loads(line)
        if args.example_id and record["example_id"]!=args.example_id: continue
        if args.gguf:
            from llamacpp import LlamaCpp
            extractor=LlamaCpp(args.gguf,args.llama_executable,args.threads,args.output/f"logs-{count+1:04d}",resume=args.resume)
        else:
            extractor=Ollama(args.model)
        result=run(record,extractor)
        stem=f"example-{count+1:04d}"
        (args.output/(stem+".json")).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
        (args.output/(stem+".html")).write_text(render(result),encoding="utf-8")
        packet_dir=args.output/(stem+"-interpretations")
        packet_dir.mkdir(exist_ok=False)
        for packet in result["udc_interpretations"]:
            name=f"{packet['source_layer']}-{packet['rank']:03d}.json"
            (packet_dir/name).write_text(json.dumps(packet,ensure_ascii=False,indent=2),encoding="utf-8")
        action_dir=args.output/(stem+"-actions")
        action_dir.mkdir(exist_ok=False)
        for packet in result["udc_actions"]:
            name=f"action-{packet['action_order']:03d}.json"
            (action_dir/name).write_text(json.dumps(packet,ensure_ascii=False,indent=2),encoding="utf-8")
        count+=1
        print(f"Completed {count}: {record['example_id']}")
        if count>=args.limit: break
    if not count: p.error("No matching records")
if __name__=="__main__": main()
