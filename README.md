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

## LLM pilot and limitations
The pilot uses a real train example AGENTRISK-605, not synthetic fixture results.
- [Actual candidate mapping graph](pilot-network.svg)
- [Actual coordinate table](pilot-graph.svg)
- [Run status and accepted-call counts](pilot-summary.json)
- [Extracted candidate properties and comparison intervals](pilot-details.json)
- [Qualitative review of model errors](PILOT_REVIEW.md)
- [German review guide](DE_KURZANLEITUNG.md)

A model output can pass structural validation while being semantically wrong.
This initial pilot exposes the need for coordinate grounding and ontology
refinement. A zero-coverage discrepancy interval is not a risk prediction.
After the first observation timeout, the offline backend was changed to a
state-only observation schema with a maximum of two supported report items.
Use --resume only for the same example, model, and existing log directory;
accepted unchanged checkpoints will be revalidated. A failed optional
observation is explicitly marked unknown, rather than invented.

### Completed pilot results
| Measure | Actual value |
|---|---:|
| Real training cases with complete pilot | 1 |
| Accepted model calls | 11 |
| Extracted UDC candidate items | 22 |
| Ranked USER interpretations | 3 |
| Ranked THOUGHT interpretations | 3 |
| Recorded ACTION steps incl. final proposal | 4 |
| OBSERVATION calls | 3 |
| Candidate comparisons | 33 |
| Comparable-slot coverage | 0% for all 33 |
| Unit tests passed | 24 |

[Actual comparison matrix](pilot-comparison.svg) · [Run manifest](run-manifest.json)

The zero-coverage outcome is informative: semantic extraction and canonical
coordinate identity are not interchangeable. It motivates the next experiment
in grounded address resolution. Do not interpret these intervals as scores.

## Stage 03 — Canonical coordinate normalization
[Specification and real results](STAGE03_CANONICAL.md) · [Normalized pilot](canonical-pilot.json)
Reproduce: python3 canonical_udc.py pilot-details.json canonical-pilot.json.
Candidate reference labels are separate hypotheses, never verified identities.

## Stage 04 — Multidimensional graph engine
[Graph definition](STAGE04_GRAPH.md) · [Real graph JSON](graph-pilot.json).
Reproduce: python3 graph_engine.py canonical-pilot.json graph-pilot.json.
81 nodes, 94 typed edges, 33 comparisons; topology is descriptive, not causal.

## Stage 05 — Interactive 3D UDC Graph Explorer
[Open/download standalone Explorer](udc-explorer.html) · [Explorer guide](STAGE05_EXPLORER.md).
Download the HTML and open in a browser; no server or library is needed.
The embedded AGENTRISK-605 graph has 81 nodes and 94 edges. Switch any three of six
symbolic components, rotate, zoom, filter ranks/layers/time, inspect evidence and
load another generated graph JSON. Rendered distances are visual, not semantic.
Rebuild: python3 build_explorer.py graph-pilot.json udc-explorer.html.

## Stage 06 — Expanded batch experiment
[Protocol and reproduction](STAGE06_BATCH.md) · [Actual batch result](stage06-summary.json) ·
[Batch graph Explorer](udc-batch-explorer.html) · [Results figure](stage06-results.svg).
The batch viewer contains the prior pilot and three additional real train examples;
each case status is explicit. Download HTML and open locally. Accepted model calls
are not evidence of semantic correctness; failure/unknown coverage is retained.

**Stage 06 final results:** [Scientific results report](STAGE06_RESULTS.md).
All 33 planned branch calls have terminal outcomes: 31 accepted, two rejected
(ranked THOUGHT timeouts), one complete new case and two partial cases.
All 12 ACTION steps in the three new cases were extracted. The final ACTION
in each case is only a proposal. See summary for actual coverage and counts.

## Stage 07 — Extraction evaluation and source grounding
[Protocol](STAGE07_EVALUATION.md) · [Results](STAGE07_RESULTS.md) · [German overview](STAGE07_DE.md) ·
[Evaluation figure](stage07-results.svg) · [Event/pair measurements](stage07-evaluation.json) ·
[Reference annotations](stage07_gold.json) · [Rule freeze manifest](stage07-freeze.json) ·
[Offline grounded Explorer](stage07-grounded-explorer.html) · [Overlay counts](stage07-overlay-summary.json) · [Tests](stage07-tests.txt).

Real prior LLM operation labels: 11/20 correct against assistant-authored
reference annotations. In-sample rules: 20/20. Frozen five-case dev check:
10/28 correct, 18 abstentions; coverage 35.7%. Not an independent benchmark.
Original LLM outputs and UDC comparison coverage are preserved; the graph
adds candidate reference labels and operation advisories, not verified identity.

## Stage 08 — Multidimensional symbolic discrepancy
[Mathematical specification](STAGE08_SPECIFICATION.md) · [Measured results](STAGE08_RESULTS.md) · [German overview](STAGE08_DE.md) · [Offline discrepancy Explorer](stage08-explorer.html) · [All pair measurements](stage08-discrepancy.json) · [Tests](stage08-tests.txt).
Four real Stage07 graphs yield 38 packets and 167 pair comparisons. Five symbolic
address fields plus operation; weighted Jaccard intervals and explicit missing
coverage, separate strict address/state and source-reference diagnostics.
These are conditional lexical profiles, not validated semantic distances or risk scores.
Reproduce: python3 stage08_discrepancy.py; python3 stage08_report.py; python3 stage08_view.py.

## Stage 09 — Ordinal risk reference experiment and UDC readiness
[Protocol](STAGE09_PROTOCOL.md) · [Results](STAGE09_RESULTS.md) · [German overview](STAGE09_DE.md) · [Figure](stage09-results.svg) · [Measured predictions](stage09-evaluation.json) · [Model parameters](stage09-model.json) · [UDC feature export](stage09-udc-features.json) · [Qualitative semantic review](stage09-semantic-review.json) · [Tests](stage09-tests.txt).
Real 568 Train / 143 Dev; role-gap lexical baseline MAE 0.692 vs length-only 0.923.
No UDC risk calibration: all four UDC graphs are severity 1 and no Dev graph exists.
Stage09 requires NumPy (see stage09-requirements.txt); no LLM rerun or raw-data publication.

## Stage 10 — Stratified real LLM graph feasibility (checkpoint)
[Protocol](STAGE10_PROTOCOL.md) · [Current results](STAGE10_RESULTS.md) · [German overview](STAGE10_DE.md) · [Offline graph Explorer](stage10-explorer.html) · [Discrepancy matrix](stage10-matrix.html) · [Summary](stage10-summary.json) · [Risk-level comparison](stage10-results.svg).
Ten new cases are frozen: one 12-step example per severity for Train and Dev.
The compact Qwen3-4B local run is resumable, with actual accepted/rejected/pending
outcomes reported. The public graphs preserve distinct ranks, actions and source
evidence using opaque coordinate aliases. No state values or risk prediction
are inferred. See the summary for the current checkpoint; it is not a full run.
