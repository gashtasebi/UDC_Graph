# Stage 08 — Multidimensional symbolic discrepancy
Abed Gashtasebi · Heinrich Heine University Düsseldorf

## Mathematical formulation

UDC remains a five-component digital address (namespace, authority, resource, selector, property) plus logical time in the graph. Stage 08 adds an operation descriptor to the five address fields to form a six-axis **comparison profile**, not a redefinition of the UDC spatial axes. Time and interpretation rank are metadata; neither is a metric coordinate.

A packet P is one explicit USER request, one ranked USER interpretation, one explicit recorded THOUGHT aggregate, one ranked THOUGHT interpretation, or one chronological ACTION. Never merge interpretations. Rank 1 is the model-estimated primary, not independently confirmed user intent. The final ACTION is a proposal. Observations remain in the original graph, not in this intent/action matrix.

For each axis k, collect the finite set S_k(P) of nonunknown strings, retaining unknown counts and the packet's coordinate domains. When both packets have complete nonempty fields and a single shared domain, compute Jaccard discrepancy:

    d_k(P,Q) = 1 - |S_k(P) intersect S_k(Q)| / |S_k(P) union S_k(Q)|

Operation can be compared across domains; address fields cannot when linguistic/digital domains differ or are mixed. Even within a linguistic domain the result is only a comparison of extracted strings. Unknown or incompatible axes receive [0,1], not an invented point value. This deliberately conservative interval is conditional on extracted fields, not a bound on hidden user intent. For complete axes [l_k,u_k]=[d_k,d_k]. With positive finite weights w_k, default all 1:

    D(P,Q) = [sum(w_k*l_k)/sum(w_k), sum(w_k*u_k)/sum(w_k)]
    C(P,Q) = sum(w_k * observed_k)/sum(w_k)

An empty packet has undefined D and C. Each complete field-set Jaccard is a metric on nonempty sets, and their weighted sum is a metric on complete profiles of the same domain (not on original texts or graphs: distinct packets can have the same profile). Incomplete interval comparisons are not asserted to be a metric. Sets discard multiplicity, field correlations, ordering and path hierarchy; lexical inequality is not semantic contradiction. Coverage is observation completeness, **not accuracy**.

Separate diagnostics: original stage03 strict unique identical candidate-address operation/before/after comparison; source-mention Jaccard only if both packets contain at least one Stage07 reference label. Neither proves identity. Advisory sensitivity substitutes a single unanimous known Stage07 rule proposal for operation only, never edits the original LLM extraction. The rule was not independently validated. No aggregation across mutually exclusive interpretations, no risk calibration and no distance from rank alone.

## Pair design and reproduction

All unordered distinct packet pairs within each case, including same-stream comparisons across interpretation ranks or action chronology. No self-pairs, no cross-case comparisons. This design is broader than previous candidate comparisons: strictly comparable pairs in this matrix do not demonstrate improved matching in earlier comparisons. Missing streams are reported explicitly; no fabricated ranks.

Run from root after fetching the repository:

    python3 stage08_discrepancy.py
    python3 stage08_view.py
    python3 -m unittest discover -v

No dataset download, model inference, dependencies or server required for this stage; it uses the four committed real Stage07 graphs (hashes recorded in output). Stage07 and earlier remain unchanged. Download stage08-explorer.html and open locally. Choose case and original/advisory mode; click a matrix cell for axis intervals, original strict diagnostics, references, ranks, steps and profile records. Use stage07-grounded-explorer.html for interactive 3D spatial projection. Axis bar lengths are symbolic discrepancies, not Euclidean distances. Blue fill means observed lower bound, hatching means uncertainty; colors of packet labels identify layers, not risk.

## Limits

No independently reviewed gold annotations of semantic equivalence, no model rerun, no official benchmark risk labels, no claimed complete enumeration of possible interpretations. The two missing ranked THOUGHT streams from Stage06 remain missing. Exact lexical profiles can disagree even when semantically equivalent or agree when semantics differ. Next scientific step: manually adjudicated semantic pairs, typed entity/property mapping, calibrated interpretation plausibility and risk evaluation with a prespecified held-out design.
