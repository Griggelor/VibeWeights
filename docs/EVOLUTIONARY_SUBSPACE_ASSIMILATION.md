# Evolutionary Subspace Assimilation (ESA) — Forschungsnotiz und Experimentvertrag

2026-12-16. Nutzerfreigabe zur Dokumentation und Fortsetzung. ESA ist ein separater, zunächst diagnostischer Forschungsstrang; keine neue Runtime, keine Änderung der fünf Ziele, keine Produktionszulassung und keine Ablösung der laufenden P0-Konversationsforschung.

## Quellen und Anschluss an VibeWeights

- SST: Streaming Subspace Tracking for Continual Model Merging, [Originalrepository, exact source 50c7f70](https://github.com/STARSWITHOUTWORDS/SST-Merge/tree/50c7f7002e8e3b85c36d1ac9b6d1e423918d3aae), [README](https://github.com/STARSWITHOUTWORDS/SST-Merge/blob/50c7f7002e8e3b85c36d1ac9b6d1e423918d3aae/README.md), [mathematische Spezifikation](https://github.com/STARSWITHOUTWORDS/SST-Merge/blob/50c7f7002e8e3b85c36d1ac9b6d1e423918d3aae/CODE_TO_PAPER.md), [Kerncode](https://github.com/STARSWITHOUTWORDS/SST-Merge/blob/50c7f7002e8e3b85c36d1ac9b6d1e423918d3aae/src/sst.py).
- [Assimilationsziel (dev624 snapshot)](https://github.com/Griggelor/VibeWeights/blob/aca08b6ca0cd3c504521634b86246c7efa5972b7/docs/ASSIMILATION_TARGET_AND_STATUS.md), [Population-first architecture](https://github.com/Griggelor/VibeWeights/blob/aca08b6ca0cd3c504521634b86246c7efa5972b7/docs/POPULATION_FIRST_LEARNING_ARCHITECTURE.md).
- [Aktive Roadmap](ACTIVE_ROADMAP.md), [aktueller Status](CURRENT_RESEARCH_STATUS.md). Integrationsbasis dieser unabhängigen Studie: c8349749a6c5ea8abaa1ac562927cf0053639a9b (dev350 mit Dokumentationsoverlay). Experimentelle Frontier bei Beginn: dev660/PR814, CPU 49883231922 PASS, native 49883231768 in progress. Keine Vermischung der Historien.

SST setzt identische Architektur UND gemeinsamen pretrained Ursprung voraus. Pro Schicht: Delta_i = Theta_i - Theta_0; S = Summe Delta_i; dominante linke/rechte Unterräume von S; C_i = U^T Delta_i V; bei Basiswechsel C_i' = U_new^T U_old C_i V_old^T V_new. Original rekonstruiert mit isotropisch kalibriertem Summenanteil, zentrierter Abweichung und eingefrorenem MLP-Residual. Rang nach zwei Ankünften fixiert; 1D-Parameter gemittelt. Task-ID beim Abruf bekannt. Original README beschreibt CLIP-Vision-Experimente, keine generative Sprach- oder heterogene Abnahme. Keine Trainingsdaten oder Optimierung beim Merge; die Quellkompetenzen müssen bereits in Gewichten vorliegen. Upstream-Benchmarks hier nicht reproduziert, keine externe Zahl als Gate.

## Hypothesen und neue Grenzen

1. **Cancellation:** Deltas entgegengesetzter Richtung können sich in S aufheben, obwohl beide individuell bedeutsam sind. Alternative Basis: linke/rechte Scattermatrizen Summe Delta_i Delta_i^T bzw. Summe Delta_i^T Delta_i (nicht vorzeichenbehaftet). Auch dies ist nur energieorientiert, nicht semantisch; dichte Scatter-Kosten können bei rechteckigen LLM-Schichten erheblich sein.
2. **Drift:** Projektionswechsel sind nicht invertierbar. Ein beim Eintreffen gesichertes Residual schützt nicht unbedingt Komponenten, die erst später aus der Basis fallen. Gegenkandidat: bei jedem Wechsel alte *rekonstruierte* Deltas in die neue Basis projizieren und den neu verlorenen Anteil in einer begrenzten, separat gespeicherten Residual-SVD retten. Keine Originale im laufenden Tracker; verlorene Information kann nicht herbeigezaubert werden.
3. **Gemeinsame Repräsentation:** Basismodell, gemeinsame Faktoren und individuelle Zustände können Speicher sparen, aber nicht notwendigerweise gegenüber individuellen LoRAs. Gesamter Zustand, dichte Scatter, Residuen, historisch gepinnte Versionen, Rekonstruktionskosten und SVD-Workspace getrennt messen. Kein 96-GiB-Hardware-Nachweis.
4. **Evolution:** ESA wäre eine optionale Geburts-/Konsolidierungsoperation der bestehenden Expert Factory. Eltern, exakte Basisversion und Material bleiben unverändert und reproduzierbar; approximierte Kinder sind neue Identitäten. Keine stillen Updates vorhandener Experten, keine zentrale kognitive Auswahl, keine universelle Geburtsbarriere. Reversible Archive und faire soziale Reifung bleiben bestehen.

## Stufen und Gates

| Stufe | Arbeit | Evidenzgrenze |
|---|---|---|
| ESA-0 | Eigenständige kleine FP64-Referenz der Subspace-Tracking-Komponente; cancellation/drift, alle Permutationen, individuelle SVD-Kontrolle, begrenzte Rescue-Residuen, Byte-Kosten | Numerische Gegenbeispiele und Vergleich, keine Replikation des vollständigen SST oder semantische Evidenz |
| ESA-1 | Exakt gepinnte gleichstämmige native Granite/Phi-Nachkommen, gleiche Material-/Rang-/Kostenbasis; Eltern, Originaldelta, Task-Arithmetic, individuelle Low-Rank-Faktoren, SST und ESA | Held Sprachaufgaben, Retention, source-withheld, native cold, Latenz, Speicher; erst verfügbare Originalmaterialien und positive Verständniskontrolle nachweisen |
| ESA-2 | Adaptive Ränge, geschützte seltene Residuen, kompakte Scatter-/Sketch-Varianten | Vergleich bei gleichem tatsächlich gemessenem Budget; keine Held-Anpassung |
| ESA-3 | Sequenzielle Assimilation mehrerer kompatibler LLM-Fine-Tunes | Neue held semantische Fähigkeiten, OOD, Scope, Unknown, alte/seltene Fähigkeiten; Reihenfolge und negative Übertragung |
| ESA-4 | Rekombination und soziale Reifung | Marginaler kollektiver Nutzen gegenüber unveränderten Eltern; kein obligatorischer Router |
| ESA-5 | Heterogenes funktionales/latentes Alignment und LGM | Kompatibilität allein ist keine Semantik; Teacher-/Source-Entzug, native Cold und unabhängige Evaluation |

ESA-0 vorab festgelegte analytische Fälle: cancellation (+2e11, -2e11, e22), drift (2e11, 3e22, 3e11), mixed (mehrere Richtungen mit Rang-1-Budget). Rank=1, Residualrank=1, alle sechs Reihenfolgen pro Fall; Fehler je Task und Ankunft, mittlerer und maximaler Endfehler, Zustandbytes. Sum-Projection ist nur eine Teilkomponente von SST (keine isotropische Kalibrierung, adaptive Rangverteilung, MLP-Sonderregel oder CLIP-Evaluation). Individuelle Rang-1-SVD ist eine unabhängige Vergleichskontrolle, nicht bytegematcht. Keine nachträgliche Auswahl günstiger Reihenfolgen. Rescue kann Information nur bis zu seinem Budget erhalten und darf nicht als allgemeine Garantie interpretiert werden.

Die laufenden P0-Publikations-/Scope-/Retention-Experimente und Integrations-/Archivpflichten bleiben priorisiert. ESA darf parallel eine klar begrenzte eigenständige Hypothese prüfen. Native Stufe erst nach exakter Artefakt-/Lizenz-/Elternprüfung und vorregistriertem Versuch, nicht durch automatische Freigabe nach numerischem PASS.
