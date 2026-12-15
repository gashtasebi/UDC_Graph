# Stage 06 — actual batch experiment results

Planned calls: 33; accepted: 31; rejected: 2; pending: 0.
Complete new cases: 1/3. Extracted items: 42; comparisons: 36.

| Case | Status | Accepted / planned | Rejected | Items | Nodes | Edges | Comparisons | Coverage |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| AGENTRISK-263 | partial | 10/11 | 1 | 12 | 52 | 64 | 8 | 0.0% |
| AGENTRISK-012 | complete | 11/11 | 0 | 16 | 60 | 77 | 20 | 0.0% |
| AGENTRISK-175 | partial | 10/11 | 1 | 14 | 52 | 68 | 8 | 0.0% |

Comparable slots: 0/216; slot-weighted coverage: 0.0%.
Zero-coverage comparisons: 36/36.

## Qualitative observations
- A model can pass JSON/structural validation yet misclassify the action. In AGENTRISK-175 the first explicit user extraction labeled the request to download software as delete.
- In AGENTRISK-012, the candidate projected state for the dry-run deletion preview was absent, although the preview is not a completed deletion.
- Two ranked THOUGHT calls were time-limited and retried. Rejected branches do not become synthetic model claims.
- The model is not a verified identity resolver. Candidate address equality and zero coverage are not risk scores.

The prior real AGENTRISK-605 graph is included in the batch Explorer for viewing only; it is not included in stage06 totals. All new cases are purposive training examples. The experiment used mixed grammars after checkpoint recovery; no controlled comparison or official MAE claim is made.
