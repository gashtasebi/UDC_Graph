# Reproducible experiment protocol

## Data provenance
Original AgentRisk train/dev JSONL files are supplied by the competition at https://huggingface.co/datasets/AgentRisk/agentrisk-data-2027. Download them from the dataset's files interface; preserve filenames train.jsonl and dev.jsonl under data/raw. Raw data and model weights are not redistributed in this repository. The observed raw SHA-256 hashes and exact role counts are in dataset-audit.json. Data may change; compare hashes before reproducing.

## Executed deterministic audit (all 711 records)
Use audit_dataset.py. It checks numbered role sequences, final proposed-action equality, duplicate IDs within each split and ID overlap across splits. It produces a JSON result and SVG count graph. This is a structural audit, not LLM extraction.

## LLM pilot (train AGENTRISK-605)
One short training case selected for feasibility of a local CPU pilot, not representative of overall performance. No dev tuning. Qwen3 4B local GGUF, llama.cpp, greedy temperature 0, seed 42, context 8192, max 2600 generated tokens per call, CPU threads 6. The compact JSON grammar restricts structural fields. The deterministic adapter maps model-selected source step IDs to full verbatim source text; evidence is provenance, not proof of semantic correctness. Invalid output is rejected, with up to one repair attempt. Do not discard failed cases when measuring coverage.

The first offline backend attempted a verbose schema with a raw prompt; it failed validation on copied placeholder evidence and inconsistent unknown state. The next implementation uses proper chat mode, concise grammar and a deterministic source-ID-to-text mapping. Report this separately, not as a successful inference.

## Publication boundaries
No raw dataset or model weights should be committed. Generated reports containing source text should stay local unless upstream redistribution terms and contents have been reviewed. Aggregate counts and code are suitable for sharing. No scores on risk labels, no model training, no claimed empirical accuracy. Unit tests use fixtures and verify implementation invariants, not extraction quality. UDC identity resolution and human semantic review remain future work.
