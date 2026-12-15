# Stage 03 – Conservative canonical coordinate mapping
Implemented after the real AGENTRISK-605 pilot. Run:

    python3 canonical_udc.py pilot-details.json canonical-pilot.json
    python3 -m unittest discover -v

The mapper normalizes known namespace aliases and explicit unknown markers, preserves case-sensitive addresses, and distinguishes linguistic claims from candidate digital addresses. Each claim retains original coordinate, state, evidence hash, operation, rank and source. Unknown/incomplete addresses receive separate IDs rather than being silently merged. A complete equal tuple may share a candidate ID but is never verified identity. App product names from explicitly defined candidate field patterns supply a separate lexical reference-label relation; common labels do not merge coordinates (bundle-ID/category/authority resolution requires environment evidence).

Real pilot: 22 items; 14 linguistic claims, 2 unresolved coordinates, 6 complete candidate coordinates, 2 candidate reference labels (not verified). All 33 candidate comparisons still have zero comparable-slot coverage. This is an honest finding: normalization does not turn abstract intent into an actual resource address. The original extracted claims remain unchanged. No fabricated aliases, no risk predictions.

Next stage: graph nodes for separate claims, candidate locations and reference-label hypotheses; preserve chronological source steps and relationships without implying verified effects.
