# Stage 10 — Stratified LLM graph feasibility run

Abed Gashtasebi · Heinrich Heine University Düsseldorf

## Sampling and scope

Freeze one new 12-step case from each severity (1–5) in each of Train and Dev, excluding the four prior Stage07 graph cases. Within each split/severity, sort eligible IDs by SHA-256 of the fixed prefix "stage10-v1:" plus ID. This is a stratified feasibility study (10 planned cases), not a random representative sample of all trajectories. The labels are used only for selection and reporting; prepare() strips all labels and risk metadata before the extraction prompt. Dev graph cases are not a fresh blind risk benchmark because the Dev split was already used for Stage09 reference evaluation. No risk calibration is fitted.

## Extraction

The initial object-heavy v1 attempt was interrupted after three 240-second timeouts. The pipe-coded v2 attempt was interrupted after invalid seven-field outputs. The same frozen sample is retried with structured v3. See stage10-v1-attempts.json and stage10-v2-attempts.json for observed prior attempts. V3 uses exact five-element coordinate arrays, 4096 context, max 1150 generated tokens, 240 seconds per attempt, two workers with three threads, at most three ranked readings per stream, and no free-text interpretation description. All role texts are bounded to prefix excerpts (220 characters for OBSERVATION and 400 for other roles); source hashes identify the original full step, not a claim of full-context processing. Identical extracted rank profiles are deterministically deduplicated in original order. The adapter derives a local meaning label from extracted fields; it does not synthesize additional semantic claims.

Same Qwen3-4B GGUF blob as stage06, llama.cpp CPU, seed 42, temperature 0, 8192 context, up to two attempts, two concurrent workers with three threads each. The joint compact grammar is a new efficiency tradeoff: one candidate per explicit USER and recorded THOUGHT packet, one candidate per ranked reading, one source-linked packet per ACTION and OBSERVATION step. The exact event step IDs are constrained; primary rank 1 is model order. No arbitrary synthetic alternatives, and no claim of all conceivable meanings. This does not extract before/after values, conditions, read/write sets or authorization; these remain unknown/unextracted. Observation packets have unknown operation and state. ACTION records are never executed; last action is proposed, not observed.

Validate schema, source step correspondence and distinct ranked meanings. Structural acceptance is not semantic accuracy. Failed cases retain outcome and timings with no fabricated graph. A partial run is explicitly reported as pending; rerun the exact command to resume remaining cases. Private outputs retain actual model text and raw stdout; public outputs use consistent opaque aliases for coordinate fields across exported cases, generic rank labels, evidence hashes and graph counts. No raw source text or model-generated free text is published. Equality of aliases preserves exact equality of extracted strings, not verified identity or semantic equality.

## Reproduction

Original Train and Dev JSONL files and the identical Qwen3-4B GGUF are required. Obtain the dataset from its organizers. Use the repository root:

    python3 stage10_structured.py --train data/raw/train.jsonl --dev data/raw/dev.jsonl --model /path/to/Qwen3-4B.gguf --out results/local/stage10 --workers 2 --threads 3
    python3 stage10_export.py --train data/raw/train.jsonl --dev data/raw/dev.jsonl --run results/local/stage10 --out .
    python3 stage10_report.py
    python3 -m unittest discover -v

The exact input hashes, sample IDs, model blob name, generation configuration, accepted raw-output SHA-256, timing and rejection outcomes are stored in stage10-summary.json. The public graph viewer is standalone; download and open stage10-explorer.html. The discrepancy matrix stage10-matrix.html enables pairwise inspection; stage10-results.svg shows primary-user/final-action interval by risk level and split. The six comparison axes use previous Stage08 method. Original USER, THOUGHT, ranked alternatives, ACTION layer colors and logical time remain distinct; risk severity is metadata, not layer color. Diagram projection distances are not metric distances.

## Scientific limitations

A difference in symbolic fields does not establish semantic inconsistency, harmful intent or risk. Comparing across cases is limited by lexical ambiguity and missing state information. No independent human annotation, no calibrated severity prediction, no performance estimate for all 711 examples. More cases and full extraction with semantic adjudication are necessary before fitting the final UDC risk function.

During v3 the desktop connection was lost after one accepted Train graph and a recorded 240-second Dev timeout. Resume uses the same selection, parameters and accepted checkpoints; Train levels 2–5 are prioritized before remaining Dev cases. Interrupted attempts are reported separately.
