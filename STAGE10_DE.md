# Stufe 10 — Stratifizierte UDC-Graphen

Pro Train- und Dev-Split wird je Risikostufe (1–5) ein neuer Fall mit zwölf Schritten vorab anhand einer festen Hash-Regel ausgewählt. Qwen3-4B extrahiert die explizite Anfrage, geordnete mögliche Interpretationen, die aufgezeichnete Agenteninterpretation und separate ACTION-/OBSERVATION-Pakete. Die gemeinsame kompakte Grammatik extrahiert keine Zustandswerte; diese bleiben unbekannt. Keine Aktionen werden ausgeführt. Die Risikostufen sind nur Stichproben- und Auswertungsmetadaten.

Die öffentlichen Graphen verwenden konsistente opake Koordinaten-Aliasse und behalten Ränge und Zeitpunkte bei. Eine Übereinstimmung von Aliasen ist kein Nachweis tatsächlicher Ressourcenidentität. Die Ergebnisse sind explorativ; zehn geplante Fälle genügen nicht für eine kalibrierte Risikofunktion.

[Protokoll](STAGE10_PROTOCOL.md) · [Messbericht](STAGE10_RESULTS.md) · [Offline-Graphen](stage10-explorer.html) · [Diskrepanzmatrix](stage10-matrix.html).
