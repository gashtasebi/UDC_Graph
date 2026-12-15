# Stage 07 — empirical extraction / reference evaluation

| Experiment | Correct / scored | Coverage | Accuracy including abstention | Selective accuracy |
|---|---:|---:|---:|---:|
| Train LLM | 11/20 | 100.0% | 55.0% | 55.0% |
| Train grounded rules | 20/20 | 100.0% | 100.0% | 100.0% |
| Dev development rules | 20/20 | 100.0% | 100.0% | 100.0% |
| Dev frozen-check rules | 10/28 | 35.7% | 35.7% | 100.0% |
| Reference baseline | 0/8 | 0.0% | 0.0% | undefined |
| Reference labels | 8/8 | 100.0% | 100.0% | 100.0% |

Unknown gold reference pairs (excluded from scored pair accuracy): 4; rule abstained on 4. These are textual reference-label relationships, not verified UDC address identities.

## Interpretation
- Train rules were designed after inspecting the four pipeline cases and first four dev cases. Their perfect in-sample score is expected and **not** a generalization result.
- The next five dev IDs were selected before inspecting the source text; rule-function hashes were frozen. The frozen rule answered only 10/28, all correct under the assistant-authored reference. Eighteen abstentions remain. No LLM dev outputs are available; no rule-vs-LLM dev comparison.
- First-item LLM operation baseline is 11/20. The coarse labels deliberately map search/inspection/navigation to read and download/install to create; this is not an exact tool-action ontology.
- Textual reference labels improve evidence links on eight authored scored pairs, but comparison coverage of original UDC coordinates remains unchanged. Scope, property, and actual identity require independent verification.
- The overlay adds advisory operation labels and literal reference-label hypotheses; original LLM claims, projected states, chronology and comparison values remain intact.
- Two failed THOUGHT calls from stage06 are retained as missing; no replacement synthetic extraction. All inputs are passive text; no action is executed.
- Reference annotations were produced by the assistant from source text, not independent human experts, not dataset risk labels. No significance test or generalization claim. Next step: human review and a predeclared larger held-out test.
