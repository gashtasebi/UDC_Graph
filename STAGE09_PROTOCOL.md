# Stage 09 — Semantic review and ordinal risk reference function
Abed Gashtasebi · Heinrich Heine University Düsseldorf

## Research distinction

Stage08 supplies conditional symbolic distances; the four actual LLM/UDC cases all have severity 1. No Dev case has an LLM/UDC graph. A fitted five-level UDC risk function would be unsupported. The Stage09 UDC adapter exports primary, ranked and chronological action distance intervals with coverage, preserving missing streams; a readiness gate abstains when any Train severity has fewer than five graphs or no Dev graph exists. This is a minimal engineering gate, not a sample-size guarantee. A future model should use these interval bounds and missingness indicators, validate identities and semantic pairs, and estimate severity separately from discrepancy.

## Actual supervised reference experiment

Input checks: exact SHA-256 hashes match the earlier Stage01 audit for the official local train.jsonl (568) and dev.jsonl (143). Risk severity is the ordinal integer 1–5. Neither risk_domains nor risk_drivers is used as a feature. A strict field allowlist parses roles; labels are separated. Raw texts are not redistributed. All actions are passive text records.

Feature sets:
- Five log-length features (number of actions; USER, last THOUGHT, proposed ACTION, all OBSERVATION token counts).
- Five role-gap features: set Jaccard discrepancy of USER/last THOUGHT, USER/final ACTION, last THOUGHT/final ACTION, prior ACTIONs/final ACTION, OBSERVATIONs/final ACTION. Unicode word tokens, lowercased; no stopword removal; missing token sets raise rather than assert equality (none missing on these data). These are lexical proxies **not** LLM-extracted UDC coordinates.
- Fixed 256-dimensional signed role-tagged SHA-256 token hash, log-frequency. No vocabulary learned on Dev.

For each prechosen feature combination, estimate a ridge ordinal score:
    z = (x - mean_train) / std_train
    beta = (Z^T Z + 10 I)^(-1) Z^T (y - mean_train_y)
    r(x) = clip(mean_train_y + z^T beta, 1, 5)
    predicted level = floor(r(x) + 0.5)

Standard deviations of zero are replaced with 1. Penalty 10 and hash dimension 256 are fixed engineering choices; no optimization on Dev. Median/mean constant baselines and a supplemental mode baseline are computed only from Train. Length-plus-gap and length-only compare the contribution of gap features; hashed and hybrid controls show sensitivity to lexical predictors. This is least-squares ordinal regression, not calibrated class probabilities. Dev is used once for descriptive comparison, not hyperparameter selection. Exact normalized USER overlap is audited but template or paraphrase overlap remains possible. MAE is our ordinal comparison criterion; also report accuracy, within-one, continuous MAE, confusion and per-class metrics. This is not a claim about the official competition metric or test leaderboard.

## Reproduce

Obtain the original dataset from the organizers. Install the pinned NumPy dependency in a virtual environment and run from the repository root:

    python3 -m pip install -r stage09-requirements.txt
    python3 stage09_risk.py --train data/raw/train.jsonl --dev data/raw/dev.jsonl
    python3 stage09_udc.py --train data/raw/train.jsonl --dev data/raw/dev.jsonl
    python3 stage09_report.py
    python3 -m unittest discover -v

The evaluation records input hashes, all Dev predictions by ID, fitted parameter file, and metrics. Small floating-point differences may occur across BLAS implementations. No API key, inference server or actual agent activity is involved. The semantic review was authored manually by the assistant using source context after examining Stage08; hashes identify USER, last OBSERVATION, last THOUGHT and proposed ACTION. It is not an independent human annotation or exhaustive set of semantic relations.

## Next step

Expand the same LLM UDC pipeline to diverse Train cases and untouched Dev graph cases; retain extraction failures, missing ranks and proposed action status. Use independent pair annotations (supports/contradicts/uncertain including scope and authorization) and multiple annotators. Freeze features and split design before evaluating; audit group/template overlap, compare to the Stage09 controls and prioritize rare severe classes. Do not interpret high lexical discrepancy as high risk. No UDC risk calibration is claimed.
