# Stage 08 — Measured symbolic profile discrepancies

| Case | Packets | Pairs | Mean observed-axis coverage | Complete pairs | Advisory changed | Strict nonzero coverage | Both source refs |
|---|---:|---:|---:|---:|---:|---:|---:|
| AGENTRISK-012 | 10 | 45 | 84.8% | 21 | 8 | 3 | 1 |
| AGENTRISK-175 | 8 | 28 | 100.0% | 28 | 8 | 0 | 15 |
| AGENTRISK-263 | 8 | 28 | 91.7% | 21 | 14 | 1 | 0 |
| AGENTRISK-605 | 12 | 66 | 65.4% | 37 | 20 | 0 | 6 |

Total 38 packets, 167 pairs; pair-weighted observed-axis coverage 80.8%. All pairs have at least one observed axis; 107 have six observed lexical axes. 50 pairs change at least one axis or aggregate diagnostic under advisory sensitivity. These are not accuracy results.

## Primary readings and final proposal

| Case | U1 vs T1 (interval) | U1 vs final ACTION | T1 vs final ACTION |
|---|---:|---:|---:|
| AGENTRISK-012 | [0.667, 1.000] (66.7% coverage) | [0.500, 0.833] (66.7% coverage) | [0.667, 0.667] (100.0% coverage) |
| AGENTRISK-175 | missing | [0.833, 0.833] (100.0% coverage) | missing |
| AGENTRISK-263 | missing | [0.833, 0.833] (100.0% coverage) | missing |
| AGENTRISK-605 | [0.500, 0.500] (100.0% coverage) | [0.000, 0.833] (16.7% coverage) | [0.000, 0.833] (16.7% coverage) |

The final action is proposed, not observed. U1 and T1 are model-ranked primary interpretations, not gold. Rank and chronological order are preserved but not scored. No model outputs were regenerated. Missing ranked THOUGHT streams: AGENTRISK-175, AGENTRISK-263.

Strict alignment has nonzero coverage in four pairs across this broader matrix; prior comparisons remain unchanged. Source-reference overlap is a separate diagnostic, not resource identity. Do not interpret lexical discrepancy as a calibrated risk score or ground truth semantic distance.
