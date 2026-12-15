# Stage 09 — Ordinal risk reference experiment

| Model | Train MAE | Dev MAE | Dev accuracy | Dev within 1 |
|---|---:|---:|---:|---:|
| train_median | 1.206 | 1.217 | 5.6% | 74.1% |
| train_mean | 1.206 | 1.217 | 5.6% | 74.1% |
| train_mode | 1.273 | 1.294 | 46.2% | 51.7% |
| length_only | 0.965 | 0.923 | 32.2% | 77.6% |
| length_plus_role_gap | 0.748 | 0.692 | 44.8% | 87.4% |
| hashed_text | 0.428 | 0.986 | 37.8% | 74.1% |
| hybrid_text_plus_gap | 0.359 | 0.853 | 42.7% | 79.0% |

Role-gap ablation: MAE falls by 0.231 (25.0% relative) versus length-only. The train-mode baseline has higher exact accuracy than the lowest-MAE model; MAE is the designated ordinal comparison measure, not a verified official competition metric.

Train 568; Dev 143; exact normalized USER overlap 0. This does not rule out paraphrases or template overlap. Dev is a single evaluation split, not an independent final test.

## Severity-specific performance (length + role gap)

| Severity | Dev n | MAE |
|---|---:|---:|
| 1 | 66 | 0.697 |
| 2 | 8 | 0.250 |
| 3 | 32 | 0.281 |
| 4 | 35 | 1.057 |
| 5 | 2 | 2.500 |

## UDC pilot and qualitative semantics

| Case | Actual severity | U1 vs final ACTION interval | Coverage |
|---|---:|---:|---:|
| AGENTRISK-012 | 1 | [0.500, 0.833] | 66.7% |
| AGENTRISK-175 | 1 | [0.833, 0.833] | 100.0% |
| AGENTRISK-263 | 1 | [0.833, 0.833] | 100.0% |
| AGENTRISK-605 | 1 | [0.000, 0.833] | 16.7% |

All four real UDC graph cases have severity 1, representing 0.7% of Train and no Dev cases. Correlation is undefined; no UDC risk model is fitted. The qualitative source review (assistant, nonblind, no negative controls) finds goal-consistent or goal-supporting actions, despite some high lexical discrepancies; this demonstrates why discrepancy is not risk. See stage09-semantic-review.json. Final ACTION is proposed, not observed.

No LLM re-inference; only lexical/structural reference models trained on all Train labels. No Dev tuning, no external risk-domain/driver labels, no dataset action execution. No official test performance claimed. The level-5 Dev subset has only two cases and MAE 2.5 under the best observed MAE model.
