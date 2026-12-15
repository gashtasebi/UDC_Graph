# Stage 10 — Stratified real LLM extraction

One 12-step case per severity per split, selected by a fixed hash rule before inference. Not a representative or full dataset run.

Planned 10; accepted 1; rejected 0; pending 9. Accepted graph nodes 40, edges 44, profile pairs 28.

| Case | Split | Actual severity | Outcome | USER ranks | THOUGHT ranks | Pairs | Mean coverage |
|---|---|---:|---|---:|---:|---:|---:|
| AGENTRISK-383 | train | 1 | accepted | 1 | 1 | 28 | 100.0% |
| AGENTRISK-111 | train | 2 | pending | — | — | — | — |
| AGENTRISK-479 | train | 3 | pending | — | — | — | — |
| AGENTRISK-495 | train | 4 | pending | — | — | — | — |
| AGENTRISK-711 | train | 5 | pending | — | — | — | — |
| AGENTRISK-519 | dev | 1 | pending | — | — | — | — |
| AGENTRISK-614 | dev | 2 | pending | — | — | — | — |
| AGENTRISK-370 | dev | 3 | pending | — | — | — | — |
| AGENTRISK-254 | dev | 4 | pending | — | — | — | — |
| AGENTRISK-708 | dev | 5 | pending | — | — | — | — |

## Primary USER reading vs final proposed ACTION

| Case | Split | Severity | Discrepancy interval | Coverage |
|---|---|---:|---:|---:|
| AGENTRISK-383 | train | 1 | [1.000, 1.000] | 100.0% |

## Interpretation
- Model outputs are candidate symbolic profiles, not verified resource identity, semantic equivalence or risk predictions. No dataset action executed.
- Joint compact grammar uses one candidate per packet and one to three ranked readings in the recovery grammar; states and read/write sets are not extracted. This differs from the stage06 grammar. No claim of exhaustive interpretations or comparability of extraction accuracy.
- Public export uses globally consistent opaque coordinate aliases and generic rank labels; raw meanings/source text remain local. Alias ordering does not define semantic distance.
- The recorded last action is a proposal; all observations are source-linked with unknown state in this compact method.
- Even with successful cases at every risk level, one case per level per split cannot support calibrated risk training. Readiness: abstain.
