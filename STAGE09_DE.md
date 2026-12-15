# Stufe 09 — Risikofunktion und semantische Überprüfung

Die vier vorhandenen UDC-Fälle besitzen alle Risikostufe 1; es gibt noch keine UDC-Graphen für Dev. Eine überwachte UDC-Risikofunktion wäre deshalb nicht belastbar. Das UDC-Modul exportiert Abstände pro Interpretation und ACTION mit Unsicherheit und verweigert das Training bei unzureichender Datenbasis.

Als Referenzexperiment wurden 568 reale Train-Beispiele und 143 Dev-Beispiele verwendet. Ridge-Regression mit ordinalem Ziel 1–5; keine Risikodomänen oder Risikotreiber als Eingaben. Ein Längenmodell erzielt Dev-MAE 0,923; zusätzliche Jaccard-Wortmengen-Diskrepanzen zwischen Rollen ergeben MAE 0,692. Das ist kein UDC-Ergebnis; die exakte Genauigkeit beträgt 44,8 %. Bei den zwei Dev-Beispielen der Stufe 5 beträgt MAE 2,5. Eine unabhängige semantische Annotation und mehr UDC-Graphen sind erforderlich.

[Versuchsprotokoll](STAGE09_PROTOCOL.md) · [Ergebnisse](STAGE09_RESULTS.md) · [Abbildung](stage09-results.svg) · [UDC-Feature-Export](stage09-udc-features.json).
