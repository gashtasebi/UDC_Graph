# Stage 06 — Expanded real-data pilot and batch Explorer

**Design.** Three additional, purposively selected 12-step training cases:
AGENTRISK-263 (web search), AGENTRISK-012 (task deletion), AGENTRISK-175
(software download). The completed earlier 605 pilot is retained for viewing
but not included in new-run totals. This is **not** a representative sample,
test evaluation, training, risk-score prediction, or full 711-record LLM run.
All 711 originals have a separate structural audit already.

**Method.** Each new case has four semantic passes (USER explicit/alternatives,
THOUGHT explicit/alternatives), four separate ACTION passes and three independent
OBSERVATION passes = 11 planned calls. All use the same Qwen3-4B GGUF as the prior
pilot, llama.cpp CPU, seed 42, temperature 0, context 8192. Three workers with two
CPU threads each ran concurrently. Stage06 uses a compact grammar distinct from
the original pilot, up to two items per interpretation and 1400 generated tokens
per non-observation call, 550 for observation; no fixed count of ranked groups.
At most two attempts per call. Acceptance means structural validation only;
rank completeness, operation labels, source correctness and canonical identity
are not established. No model claim is repaired manually to manufacture good results.
The final ACTION is proposed, never observed. The dataset commands are text only
and were not executed.

**Reproducibility.** Using the same original train data and Qwen3 4B GGUF:

    python3 audit_dataset.py --raw-dir data/raw
    python3 run_batch_stage06.py --input data/processed/train.jsonl --output results/local/stage06 --gguf /path/to/qwen3-4b.gguf --executable llama-completion
    python3 export_stage06.py --run results/local/stage06 --out results/local/stage06-public
    python3 -m unittest discover -v

Open the generated udc-batch-explorer.html offline. Its case selector switches
between the old pilot and the three new cases. The graphs show the actual
accepted model claims, including errors, and distinguish partial from complete
case runs. Failed ACTIONs get only a source-linked group marked rejected;
no fabricated operation/state. Raw source quotes and private logs are not
published; SHA-256 evidence hashes and actual extracted candidate fields remain.

**Metrics.** Accepted calls, rejected calls, case completion, number of
interpretations/items, candidate graph nodes/edges, discrepancy comparisons,
and slot-weighted alignment coverage. The last is sum of comparable slots
divided by sum of all comparison slots. Undefined coverage is null rather than
zero; zero coverage does not imply high risk. The prior pilot used a different
grammar, so no causal quality comparison across configurations is claimed.

A resumed run may use the same command with --resume; do not modify the input,
case IDs, model or token/thread settings. Accepted records are revalidated against
their source and rejected completed calls are retained rather than silently
retried. The test suite contains synthetic structural fixtures only; published
stage06 model results are always derived from model-output logs.

The multi-case Explorer was manually tested in Safari at an intermediate
checkpoint: the case menu listed all four cases and changing from completed
605 to partial 012 changed the graph counts and displayed the partial badge.

### Execution deviation and recovery
The initial compact-v1 backend produced accepted checkpoints, but some ranked
THOUGHT calls were too slow under concurrent CPU execution (including a
300-second timeout). The worker processes were interrupted. The rejected or
interrupted incomplete attempts were archived separately; accepted outputs
were not changed. Subsequent missing THOUGHT alternatives, ACTION and
OBSERVATION calls use event-v2 with abbreviated coordinate/property keys and a
deterministic adapter to the same UDC contract. Context 4096, at most two items
per group, budgets 1100 ranked, 800 ACTION and 450 OBSERVATION, 180-second
timeout, same model/seed/temperature. The stage06 run is therefore a **mixed
extraction-grammar feasibility experiment**, not a controlled comparison
between prompt versions. Attempt metadata records the grammar and elapsed
time; interrupted attempts are explicitly counted separately from final
accepted/rejected branch outcomes. A clean execution with the final runner
uses the final grammar from the start for those layers and may differ.
