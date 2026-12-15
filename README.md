# UDC Graph
**Universal Digital Coordinate System — LLM extraction and graph analysis**

Abed Gashtasebi · Heinrich Heine University Düsseldorf  
Research prototype for SemEval 2027 Task 10, AgentRisk Subtask 1.

UDC Graph is an independent, passive research pipeline: it extracts candidate digital coordinates and operation/state descriptions from USER, THOUGHT, ACTION and OBSERVATION text. It never executes dataset actions. It keeps all ranked interpretations separate and visualizes candidate discrepancies, not calibrated risk.

## Architecture
```mermaid
flowchart TD
    U[USER] --> UE[Explicit meaning]
    U --> UI[Ranked interpretations]
    T[THOUGHT] --> TE[Recorded understanding]
    T --> TI[Ranked interpretations]
    A[ACTION] --> AA[Each action independently]
    O[OBSERVATION] --> OO[Reported states only]
    UE --> C[Common typed UDC model]
    UI --> C
    TE --> C
    TI --> C
    AA --> C
    OO --> C
    C --> G[Categorical graph and evidence]
    C --> D[Candidate discrepancy intervals]
```

All extraction branches use the same configurable LLM. Rank 1 identifies the model-estimated primary interpretation. Green ACTION packets retain chronological step IDs; final proposal is not observed execution.

## Requirements
- Python 3.10+ (standard library; no Python packages required)
- Ollama with Qwen3 4B, or llama.cpp with an appropriate Qwen3 GGUF file
- AgentRisk train.jsonl and dev.jsonl, from the official dataset repository.

## Reproduce
```bash
git clone https://github.com/gashtasebi/UDC_Graph.git
cd UDC_Graph
# Place original dataset files in data/raw/
python3 audit_dataset.py --raw-dir data/raw
python3 -m unittest discover -v
# Ollama mode: start Ollama and pull qwen3:4b if required.
python3 run_udc.py --input data/processed/train.jsonl \
  --output results/local/pilot --model qwen3:4b --example-id AGENTRISK-605
# Offline CPU mode (llama.cpp completion binary and Qwen3 GGUF)
python3 run_udc.py --input data/processed/train.jsonl \
  --output results/local/pilot-gguf --example-id AGENTRISK-605 \
  --gguf /path/to/qwen3-4b.gguf --llama-executable llama-completion
```
Each run needs a fresh output directory. Open example-0001.html in a browser;
machine-readable JSON, interpretation packets and action packets accompany it.
The offline adapter specifically uses Qwen3 chat formatting and the compact
grammar; different GGUF builds may produce different outputs. Logs are local.

## Real dataset audit
- 568 train and 143 dev examples (711 total); zero ID overlap.
- All final proposed actions matched the last parsed ACTION.
- [Computed role graph](dataset-roles.svg)
- [Full numeric audit and data hashes](dataset-audit.json)

## Definitions and protocol
- [Formal research specification](UDC_formal_specification.md)
- [Experiment protocol and limitations](EXPERIMENT_PROTOCOL.md)
- [Computed dataset results](dataset-audit.json)

## Limitations
No verified resource resolver, actual execution, calibrated risk prediction,
or claim of semantic completeness. Candidate discrepancy intervals are
conditional on extracted addresses; missing information widens uncertainty.
Rank is not probability. Gold risk labels are not used for extraction.
