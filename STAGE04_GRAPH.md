# Stage 04 — Typed multidimensional graph engine
Run: python3 graph_engine.py canonical-pilot.json graph-pilot.json

The graph is a directed multigraph with distinct group, claim, location, candidate reference-label and source-step nodes. Every claim retains its five symbolic coordinate components, optional time (ordinal source step), original coordinate, operation, state, evidence references and rank. Groups retain primary interpretation flags. Location/read/write edges describe candidate claims, not verified identity. Time edges are explicit chronology only, never causality; prior ACTION events and final proposed ACTION are distinct. No action is executed.

Real pilot results: 81 nodes (22 claims, 15 groups, 30 locations, 2 candidate labels, 12 source steps); 94 typed edges including 3 chronological ACTION edges. All 33 comparisons carried forward unchanged. The graph retains 22 claims even when coordinates or evidence overlap, and does not assign Euclidean distances or manufacture alignment. All 33 tests passed. Source-step time is discrete, not wall clock.

Next: categorical 3D projection with selectable axes, filters, zoom, rotation and node inspection.
