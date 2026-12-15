# Stufe 07 — Überprüfung der Operationsextraktion und der Referenzen

Die vier bisherigen realen Trainingsbeispiele werden erneut ausgewertet, ohne die ursprünglichen LLM-Ausgaben zu verändern. Die Referenzannotation stammt vom Assistenten und ist keine unabhängige menschliche Goldannotation.

- LLM: 11 von 20 Operationen stimmen mit der vorgeschlagenen Referenz überein.
- Textbasierte Regeln: 20 von 20 in den Entwicklungsbeispielen (Train).
- Fünf weitere Dev-Beispiele nach Einfrieren der Regeln: 10 von 28 Operationen beantwortet und korrekt; 18 Enthaltungen. Abdeckung 35,7 %. Keine neue LLM-Inferenz für diese Dev-Beispiele.
- Acht ausgewertete Referenzpaare: ursprünglicher Vergleich enthält sich in allen acht Fällen; explizite Textreferenzen stimmen in acht Fällen mit der Annotation überein. Vier unklare Paare bleiben unklar. Das ist kein Nachweis tatsächlicher Ressourcenidentität.
- Der Graph erhält acht zusätzliche hypothetische Referenzknoten und 34 Kanten. Die ursprünglichen Koordinatenvergleiche bleiben unverändert.

Zur Reproduktion: [Versuchsprotokoll](STAGE07_EVALUATION.md), [Ergebnisse](STAGE07_RESULTS.md), [Messdaten](stage07-evaluation.json). Die [HTML-Datei](stage07-grounded-explorer.html) herunterladen und lokal im Browser öffnen. Die Daten sind reale Extraktionsergebnisse; die Regelbewertung ist explorativ und kein offizieller Risk-Level-Benchmark.
