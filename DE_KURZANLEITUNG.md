# Kurzanleitung für die wissenschaftliche Begutachtung

**Projekt:** UDC Graph – sprachbasierte Modellierung von Aktionen autonomer KI-Agenten  
**Autor:** Abed Gashtasebi, Heinrich-Heine-Universität Düsseldorf

Das Ziel ist eine nachvollziehbare Darstellung von Benutzerintentionen, möglichen Interpretationen, aufgezeichneten Agentenüberlegungen, Aktionen und Beobachtungen in einem gemeinsamen typisierten digitalen Koordinatenraum. Die Koordinaten sind symbolisch, nicht euklidisch. Die grafische Darstellung ist eine kategoriale Projektion. Die Sternmarkierung steht für die vom LLM zuerst eingeordnete Interpretation, nicht für eine verifizierte Benutzerintention.

1. Python 3.10+ bereitstellen.
2. Originaldaten (train.jsonl und dev.jsonl) aus dem offiziellen AgentRisk-Datensatz herunterladen und in data/raw/ speichern.
3. `python3 audit_dataset.py --raw-dir data/raw` ausführen. Die Hashwerte mit dataset-audit.json vergleichen.
4. `python3 -m unittest discover -v` ausführen.
5. Entweder Ollama mit qwen3:4b oder llama.cpp mit lokalem Qwen3-GGUF verwenden. Die genauen Befehle stehen in der README.
6. Die erzeugte HTML-Datei im Browser öffnen; JSON-Dateien dokumentieren einzelne Interpretationen und Aktionen.

Die bislang implementierte Differenzanalyse unterscheidet übereinstimmende, abweichende und unbekannte Eigenschaften. Für N>0 liefert sie ein bedingtes Intervall [D/N, (D+Q)/N]. Es ist keine kalibrierte Risikowahrscheinlichkeit und kein Nachweis semantischer Korrektheit.

Der vollständige Datensatz wurde strukturell geprüft. LLM-Pilotresultate sind separat gekennzeichnet; die Stichprobe ist nicht repräsentativ. Es gibt keine Aussage zur offiziellen MAE oder zur wissenschaftlichen Überlegenheit gegenüber Baselines. Fehlerhafte Modellinterpretationen werden als Limitation dokumentiert. Es wurden keine Aktionen aus dem Datensatz ausgeführt.
