"""Embed a graph JSON into a standalone offline HTML viewer."""
import argparse,json
from pathlib import Path
def generate(graph,template):
    if graph.get("schema")!="udc-multigraph-1":raise ValueError("Expected UDC graph")
    # Escape all '<' so script closing sequences cannot escape JSON.
    payload=json.dumps(graph,ensure_ascii=False,separators=(",",":")).replace("<","\\u003c")
    if template.count("__GRAPH_JSON__")!=1:raise ValueError("Invalid template marker")
    return template.replace("__GRAPH_JSON__",payload)
def main():
    p=argparse.ArgumentParser();p.add_argument("graph",type=Path);p.add_argument("output",type=Path);a=p.parse_args()
    template=Path(__file__).with_name("explorer_template.html").read_text();a.output.write_text(generate(json.loads(a.graph.read_text()),template))
if __name__=="__main__":main()
