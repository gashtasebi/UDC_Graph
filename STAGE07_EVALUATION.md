# Stage 07 — Operation and evidence-reference evaluation

## Protocol

For the four previously extracted real train cases, annotate the USER and ACTION source steps with coarse operation classes. The reference annotation is an assistant-authored research proposal, not an official dataset label or independent human judgement. Source SHA-256 fingerprints ensure exact matching. Use the first extracted item of the corresponding LLM group as baseline. Measure separately:

- Coverage = answered / scored.
- Inclusive accuracy = correct / scored (abstentions count as incorrect).
- Selective accuracy = correct / answered, undefined if none answered.

Unknown reference annotations are excluded from scored denominators. The rule supplement reads source text only, not model predictions, risk labels or gold. Its lexicon and rules were designed on four train and first four sorted dev cases. The next five dev IDs were chosen before inspecting them; function hashes and IDs are in the freeze manifest. This is a small within-study check, not a blinded benchmark or independent evaluation.

Reference-pair evaluation uses 12 authored train pairs: eight scored same/different reference-label pairs and four unresolved. Compare exact canonical candidate tuple overlap (otherwise abstain) to explicit source-reference label overlap. A label is not a verified address, resource identity, causal effect, or proof of execution. Reference pairs are purposive and in-sample.

## Reproduction

With the same dataset files supplied by the task organizers, use the stage 01 dataset preparation (see README). No LLM inference is needed to reproduce this evaluation from committed prior extraction outputs. Run in repository root:

    python3 audit_dataset.py --raw-dir data/raw
    python3 stage07_eval.py --train data/processed/train.jsonl --dev data/processed/dev.jsonl
    python3 stage07_overlay.py --train data/processed/train.jsonl > stage07-overlay-summary.json
    python3 stage07_report.py
    python3 -m unittest discover -v

The dataset itself is not redistributed. The committed evaluation JSON includes every scored event and pair, predictions, references and hashes. The rule hashes are checked by tests. The generated offline HTML contains the four prior graphs with supplemental candidate reference nodes (8 new nodes and 34 edges); 21 operation advisories, 10 different from original labels. None replaces the LLM outputs. The original UDC coordinate comparison coverage is unchanged. View the graph and use the detail pane to inspect advisories; the original user, thought, interpretation-rank, action and observation distinctions are preserved. Download the standalone HTML rather than opening the GitHub source preview.

## Limitations and follow-up

See STAGE07_RESULTS.md for actual measurements and their denominators. Rules are an auditable supplement, not a replacement for LLM interpretation generation. The frozen dev check reveals low coverage; more independent annotation, a larger predeclared held-out test and a proper grounded operation/identity ontology are needed before claiming generalization. No actual agent operation was executed, and no official risk classification was evaluated.
