# Dory 2.0 und VibeWeights · Entscheidung zur Assimilation

23. Dezember 2026 · [PT11AQ](PT11AQ_RESULTS.md) · [Roadmap](ACTIVE_ROADMAP.md)

**Empfehlung.** Zuerst eine getrennte, abschaltbare Lehrerrolle auf einer Sprachaufgabe prüfen. Eine direkte Übernahme des rekurrenten Blocks wäre erst nach Nachweis einer eigenständig erhaltenen Kompetenz sinnvoll. In PT11AQ wurden keine Dory-Dateien geladen oder Gewichte importiert.

## Welche Gemeinsamkeit tatsächlich vorliegt

NVIDIA beschreibt ein Sprachmodell mit rund vier Milliarden Parametern. Ein gemeinsamer Mittelteil aus 24 Schichten wird je nach angefordertem Budget ein- bis viermal angewendet. Der ursprüngliche Eingang bleibt verfügbar. Ein gelerntes Tor steuert die Zustandsänderung je Kanal. Der Schleifenzähler allein wäre mehrdeutig. Daher werden Fortschritt und Gesamtbudget mitgegeben. Beim Übergang zu gemischten Tiefen bleiben die bisherigen Ausgaben anfangs erhalten.

Für die anschließende Selbstunterrichtung bewertet der jeweils tiefere Durchlauf die selbst erzeugten Token des kürzeren. Die beiden mittleren Lehrer verändern sich mit dem Modell. Die tiefste Referenz bleibt für diese Phase eingefroren. Diese Form des Lernens setzt bereits eine brauchbare längere Berechnung voraus. NVIDIA berichtet auch Rückgänge bei einzelnen Aufgaben nach der Destillation. Der Nachweis stammt aus einem vortrainierten und nachtrainierten Sprachmodell. Dasselbe Verfahren für eine kleine Bewegungsvorhersage muss eigenständig getestet werden.

Unsere [Korrekturschleife](../src/vibeweights/depth11aq.py) verwendet geteilte Parameter, Originaleingang, adaptive Korrektur und einen fixierten tiefsten Lehrer. Die Ausgänge sind kontinuierliche Messgrößen. Eine quadratische Anpassung ersetzt den Vorteil aus Tokenwahrscheinlichkeiten. Eine zusätzliche [gelernte Stoppentscheidung](../src/vibeweights/agency11aq.py) verteilt den Rechenaufwand pro Fall. Diese Entscheidung geht über das von NVIDIA beschriebene vorab angeforderte Budget hinaus. VibeWeights hat damit weder Dory reproduziert noch dessen Fähigkeiten erworben.

## Welche Form der Assimilation wäre aussagekräftig?

| Versuch | Zu prüfende Frage | Entscheidender Gegenversuch |
| --- | --- | --- |
| Unverändertes Dory als Gast | Liefert es auf unseren eigenen Aufgaben bei größerer Tiefe bessere Begründungen oder Korrekturen? | Gleiche Eingabe, gleiche Ausgabebedingungen, eine, zwei und vier Schleifen. Kosten je richtigem Fall einschließlich Fehlversuchen. |
| Getrennte Lehrerrolle | Kann VibeWeights eine Methode aus Vorhersage, Gegenbeispiel und Korrektur übernehmen? | Lehrer abschalten. Antworten, Abruf und frühere Beispiele sperren. Neue Gegenstände und andere Formulierungen vorlegen. |
| Gelernte Verbindung zu inneren Zuständen | Ermöglicht der zusätzliche Informationsweg einen eigenständigen Vorteil? | Identische Kosten mit Textlehrer, Adapter allein, zufälligen oder vertauschten Zuständen vergleichen. Herkunft und Widerruf prüfen. |
| Übernahme eines Teilnetzes | Bleibt eine definierte Leistung nach Entfernen des restlichen Gastmodells erhalten? | Ausgangsmodell exakt reproduzieren. Teilnetz unter Abschaltung und Austausch einzelner Wege prüfen. Keine Kopplung an den Weltbildkern. |

**Warum die Reihenfolge wichtig ist.** Beim [früheren Phi-Versuch mit Abruf](PT03_SCOPE_RESULTS.md) gelang die Anwendung einer bereitgestellten Regel innerhalb enger Frageformen. [Ohne Abruf](PT03_RESULTS.md) scheiterten beide veränderten Zustände bereits in der Übungsphase. Für den nächsten Versuch sollten wir zuerst einen Fall wählen, in dem Dory zwischen einem und mehreren Durchläufen tatsächlich einen Unterschied macht. Einen bloßen Abruf einer fremden Lösung würden wir sonst leicht mit Übertragung verwechseln.

**Konkrete erste Aufgabe.** Zwei veränderbare, sprachlich gelernte Regeln kombinieren. Der Schüler macht eine eigene Vorhersage und kann eine Gegenprobe beim Gast anfordern. Der Gast bekommt keine Prüfantworten. Eine bestätigte Korrektur ersetzt später eine Regel. Geprüft werden neue Kombinationen, zutreffende Enthaltung bei fehlenden Angaben, Rücknahme, Neustart und Erhalt alter Regeln. Wir sollten die Lehrertexte bei gleichem Beispiel- und Rechenbudget mit eigenen längeren Durchläufen vergleichen. Auswerten, ob der Schüler selbst eine brauchbare Gegenprobe entwirft. Ein Gast, der nur während seiner Anwesenheit hilft, bleibt ein Werkzeug.

## Technische Vorprüfung

Die [Modellkarte](https://huggingface.co/nvidia/NVIDIA-Nemotron-Labs-Dory2.0-4B-BF16) nennt OpenMDW-1.1 und beschreibt BF16, NVFP4 und GGUF. Eine grobe Untergrenze für vier Milliarden BF16-Gewichte beträgt 8 GB dezimal. Dazu kommen Zustände, Kontext, Laufzeitumgebung und gegebenenfalls Kopien. Für GGUF verweist NVIDIA auf einen speziellen Stand von llama.cpp. Die dokumentierten Beispiele für Metal und CUDA liefern noch keinen Laufzeitnachweis für Windows mit Strix Halo. Vor einer Übernahme sind Revision, Tokenizer, Speicherverbrauch, numerische Übereinstimmung und tatsächliches Verhalten der Schleifeneinstellung auf dem Zielgerät zu prüfen.

Dory kombiniert Gated DeltaProduct, Attention und MLP. Die Rückkopplung verwendet modellabhängige Zustände und Konditionierung. Die 64 inneren Einheiten der PT11AQ-Spezialisten besitzen keine nachgewiesene Entsprechung zu diesen Kanälen. Auch ein passendes Matrixformat würde diesen Nachweis nicht ersetzen. Eine Textverbindung erlaubt zuerst einen unabhängigen Kompetenztest. Für eine spätere Verbindung innerer Zustände werden Messzugriff auf die jeweiligen Schichten sowie ein getrennt trainierter Übersetzer benötigt.

## Primärquellen

- [NVIDIA, Dory2.0 4B, 22. Dezember 2026](https://research.nvidia.com/labs/nemotron/dory2.0/) beschreibt die konkrete Architektur, Selbstunterrichtung und Ergebnisse.
- [One Model to Loop Them All, Oktober 2026](https://arxiv.org/abs/2610.12582) untersucht das Training mit unterschiedlichen Tiefen. Die Arbeit ist die methodische Grundlage. Die späteren Messwerte zu Dory 2.0 stammen aus dem Projektbericht.
- [NVIDIA-Modellkarte und Ausführungshinweise](https://huggingface.co/nvidia/NVIDIA-Nemotron-Labs-Dory2.0-4B-BF16) für Modellformate und Referenzumgebungen.
