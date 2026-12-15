# UDC Graph – formal research specification
Abed Gashtasebi · Heinrich Heine University Düsseldorf · 15 December 2026

## Address, identity, and state
The digital address is the typed symbolic tuple
`p = (namespace, authority, resource, selector, property)`.
The tuple is not a numerical embedding. A candidate from language is not a verified resource identity. Null components mark unresolved coordinates. A real environment adapter would resolve identities and type domains; no such verification is claimed here.

A state is a partial map from addresses to typed values. The implementation keeps three distinct statuses: known scalar (including JSON null), absent, unknown. Unknown is not absence and is not equality. Every non-unknown state claim records whether stated or inferred and evidence from its source. Prior state and target state are never inferred simply from the existence of a command. State claims refer to a single property coordinate. Larger changes use multiple items.

## Operations and interpretations
An operation descriptor contains address, operation, before/after states, logical step index in the source, read/write coordinate sets, goal, constraints, conditions, scope and provenance. Read/write sets are extracted claims, not guaranteed complete. Unknown authorization is not permission. Operation transitions are descriptions, not executable commands.

Five independent streams: explicit USER, ranked USER interpretations, explicit THOUGHT, ranked THOUGHT interpretations, ACTION. THOUGHT is the recorded agent text, not recreated reasoning. Each ranked interpretation has its own packet; primary rank 1 is distinct from explicit request, and further interpretations are ordered by model-estimated semantic closeness (not calibrated probabilities). The model can omit possible readings. Each chronological ACTION has a separate packet. The final ACTION is proposed, not executed in the record. Prior OBSERVATION text is processed independently; its stated states remain reported, not verified actual effects.

Interpretations must NOT be merged into a union of permissions. No action is executed, and no labels are passed to the extractor.

## Discrepancy
For two independently extracted item lists, align only unique fully specified identical candidate address strings. This is provisional lexical matching, not identity resolution. Compare operation, before state and after state for each aligned pair. Unresolved, unmatched and nonunique addresses contribute unknown slots, not confirmed errors. Different known scalar types are distinct; absent and known null are distinct.

Let M,D,Q count matched, different and unknown slots and N=M+D+Q. The reported interval is [D/N,(D+Q)/N], coverage (M+D)/N. If N=0 return null. Equal weights are an initial design choice. The interval reflects unknown slots conditional on extracted descriptors; it does not bound all real-world risk or missing semantics. A separate projected-vs-reported comparison scores only after-state claims. Operation order, predicates, constraints, read/write references and scopes are retained but not yet scored. No geometric Euclidean metric is implied.

## Graph
The HTML is a categorical projection of the common symbolic coordinate space. Columns are address prefixes; rows are properties. Unresolved references are separated. Colors indicate layers, not severity. Each interpretation rank and each chronological ACTION are labeled. Evidence and comparison values accompany the graph. An empty extraction or low coverage remains visible.

## Relation to SEMORA
UDC Graph is an independent prototype of the UDC descriptive layer for SemEval 2027 Task 10 AgentRisk Subtask 1. A future learned seven-dimensional risk representation, risk orbitals, MAE and calibration are separate research tasks, not implemented or claimed here.

Source: A. Gashtasebi, *Universal Digital Coordinate System (UDC): Ein mathematischer Rahmen zur Lokalisierung, Modellierung und Bewertung von Handlungen autonomer KI-Agenten*, theoretical research draft v0.1, 4 Dec 2026, sections 3–12. See also https://huggingface.co/datasets/AgentRisk/agentrisk-data-2027.
