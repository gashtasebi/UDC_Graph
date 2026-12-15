# Stage 05 — Interactive UDC Graph Explorer
Open udc-explorer.html locally in a browser (download the HTML from GitHub first; GitHub source preview does not execute scripts). It is self-contained, offline, and requires no JS library or server. The embedded graph is the actual AGENTRISK-605 pilot with 81 nodes, 94 edges and six symbolic coordinate components. No synthetic positions claim physical or metric meaning.

Rebuild:
    python3 canonical_udc.py pilot-details.json canonical-pilot.json
    python3 graph_engine.py canonical-pilot.json graph-pilot.json
    python3 build_explorer.py graph-pilot.json udc-explorer.html

Choose three distinct axes from namespace, authority, resource, selector, property and time. Category order is lexical (time is numeric source step; unknown separate), plotted in a three-dimensional coordinate layout with two rotations and zoom. Do not interpret rendered distance as semantic or risk distance. Nodes sharing a position have small deterministic display offsets to make selection easier. Select a node by mouse, keyboard or list to inspect original and normalized addresses, before/after state, evidence references and candidate status. Filter six evidence layers plus structural nodes, node types, primary interpretations, edges and source steps; other graph JSON files can be opened locally. Gray reference-hypothesis edges are unverified, green ACTION chain is chronological only.

Validation: 36 tests passed (including embedded real JSON and JavaScript syntax check). Safari manual check: explorer opened on AGENTRISK-605, default 69/81 nodes and 61/94 edges with endpoints visible; primary filter changed to 61/81 nodes and 51/94 edges; clicking tune guitar revealed linguistic_claim, verified false. Default source-step nodes are hidden; enable to see all 81 nodes. The final graph still has 33 zero-coverage discrepancy comparisons; no claim of verified identity or risk accuracy.

The current Explorer contains one real completed pilot, not LLM results for the entire 711-record dataset. Future cases can be generated and loaded using the same format.
