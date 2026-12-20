# PT03 · Regelauswahl bestanden

20. Dezember 2026 · [Vorabfestlegung](PT03_PLAN.md) · [Umsetzung #911](https://github.com/Griggelor/VibeWeights/pull/911) · [Modelllauf](https://github.com/Griggelor/VibeWeights/actions/runs/50607439002) · [Testmatrix](https://github.com/Griggelor/VibeWeights/actions/runs/50607438855) · [Rohdaten](evidence/pt03/) · [Alle Fälle](evidence/pt03/comparison.json)

**PASS_SCOPED.** Das neue Verfahren findet anhand der Frage den zuständigen bestätigten Eintrag. Mit diesem Text beantwortet Phi sämtliche Anwendungen richtig. Die sechs Fälle ohne Beleg pro Reihenfolge fängt die Anwendung vor der Generierung ab. In einer separaten Prüfung ohne Regeln enthielt sich das unveränderte Phi ebenfalls in allen unbelegten Fällen. Der ursprüngliche PT02-Abbruch bleibt gültig.

## Was ändert die Reihenfolge?

Die gleiche Aufgabe wurde zweimal gestellt. Nur die beiden Regeltexte wechselten den Platz, die Schlussfrage blieb gleich. A steht für nalo bzw. zema, B für vemi bzw. firo.

| Familie | Nötige Regel zuerst | Nötige Regel zuletzt | In beiden Lagen richtig | Nur zuerst | Nur zuletzt | Beide falsch |
|---|---:|---:|---:|---:|---:|---:|
| Drachen | 4/8 | 8/8 | 4 | 0 | 4 | 0 |
| Truhen | 5/8 | 7/8 | 4 | 1 | 3 | 0 |
| Summe | 9/16 | 15/16 | 8 | 1 | 7 | 0 |

Acht der 16 Zuordnungen wechseln mit dem Tausch. Sieben werden richtig, wenn die betreffende Regel zuletzt kommt, eine wird falsch. Beim Drachen Hibu mit Kreis wählt Phi in nalo zuerst Red und nach dem Tausch Blue. In vemi wechselt es ebenfalls von Red zu Blue, obwohl dort Red richtig wäre. Bei Zemu in firo wählt Phi die richtige Klasse Silver nur dann, wenn die Regel zuerst kommt. Die Daten stützen einen Positionseffekt in diesen Dialogen. Ein pauschales Übernehmen der letzten Regel wäre unzuverlässig. Reihenfolge und Nähe zur jeweiligen Einleitung sind gemeinsam verändert. Die wenigen verwandten Fälle erlauben keine Aussage über alle Gespräche.

## Vergleich der vollständigen Antworten

| Familie und Reihenfolge | Dialogpaare | Einzelne Anwendungen | Dialogkontrollen | Paare mit Auswahl | Kontrollen mit Auswahl | Gewinne / Verluste |
|---|---:|---:|---:|---:|---:|---:|
| Drachen AB | 2/4 | 6/8 | 3/5 | 4/4 | 5/5 | 4 / 0 |
| Drachen BA | 2/4 | 6/8 | 2/5 | 4/4 | 5/5 | 5 / 0 |
| Truhen AB | 1/4 | 5/8 | 3/5 | 4/4 | 5/5 | 5 / 0 |
| Truhen BA | 3/4 | 7/8 | 4/5 | 4/4 | 5/5 | 2 / 0 |

Acht zusätzliche richtige Anwendungen und acht vermiedene unbelegte Behauptungen über beide Reihenfolgen. Die sechs Negativkontrollen je Reihenfolge sind zwei fremde Welten, zwei verdeckte Zeichen und zwei nicht geregelte Zeichen. Im ungefilterten Gespräch erhalten beide fremden Welten in beiden Reihenfolgen eine konkrete Klasse. Die zwei Anker Tokyo und twelve sind unabhängig vom Regelkontext und werden je Familie als Kontrollzeilen gezählt. Gleiche Modellaufrufe und Wiederholungen liefern keine zusätzlichen unabhängigen Fälle.

### Was hat das Modell selbst geleistet?

- Je Reihenfolge wählt die Anwendung bei 16 Fragen die vollständige aktuelle Regel. Phi erzeugt alle 16 Antworten frei. Die Auswahl hat keinen Zugriff auf die Zielklasse. Die manuell bestimmte Weltregel allein erreicht in beiden Familien ebenfalls 4/4 Paare und 5/5 Kontrollen. Gleiche Eingaben teilen sich die generierte Antwort.
- Die Anwendung beantwortet die sechs unauflösbaren Fragen selbst mit Unknown. Bei der separaten Bedingung ohne Regel erzeugt Phi Unknown für sämtliche 16 Anwendungen und sechs Negativfälle. Beide Anker bleiben richtig.
- Nach dem erneuten Öffnen des Journals ändert eine bestätigte Korrektur alle acht betroffenen Ausgaben. Die übrigen acht bleiben richtig. Nach Widerruf enthält sich die Anwendung bei allen acht betroffenen Fragen. Die übrigen acht Antworten kommen weiterhin korrekt von Phi. Alle Kontrollen bleiben erhalten. Die im Journal noch unbestätigte Änderung und die abweichende Relation führen zu keinem Fehltreffer. Das ist eine Revision des externen Wissens. Aussagen über das Entfernen von Wissen aus Modellgewichten lassen sich daraus nicht ableiten.

## Integrität und Grenzen

Stand `bae8697cb34d1cc3b38fbb0857fd11eacd39a715`. Je Familie zwei unabhängige Runner mit je 49 Modellaufrufen. Zusammen 196 Generierungen inklusive Wiederholungen. Viermal derselbe Checkpoint von Phi-4-mini-instruct. Alle Auswahlprotokolle, Eingaben, Modellidentitäten und Ausgabetoken stimmen pro Familie bytegenau überein. Das verglichene ZIP-Artefakt hatte SHA-256 `bcd12f8a5d9819aa8bd61e43e887cf939a1917fde29a2dd371787bf7536d15cb`. Die [zehn Dateien](evidence/pt03/checksums.json) sind separat fixiert. Mit Python 3.12 vom Projektstamm über `python scripts/review_scope03.py` ohne Modell nachrechnen. Die letzte Zeile ist PASS_SCOPED. Die vier CI-Kombinationen aus Ubuntu, Windows und Python 3.12 bzw. 3.13 bestanden je 1.434 Tests mit zwei Warnungen.

Die [Auswahl](../src/vibeweights/scoped_selection.py) unterstützt begrenzte englische Frageformen und zwei Eigenschaften. [respond](../src/vibeweights/scoped_answer.py) verlangt ein offenes Application-Journal, die Frage, eine Generierungsfunktion und einen Empfänger für das Auswahlprotokoll. Der Host bestätigt die Regeltexte. Das Verfahren ist nur für diese kontrollierte Verarbeitungskette freigegeben. Der normale Chat und die Gewichte bleiben im Vorversuch unverändert.

Der [nächste Lauf](PT03_TRANSFER.md) prüft zuerst die unveränderte Referenz am Übungswortlaut. Erst danach kann ein eigener Gewichtsvergleich ohne Abruf folgen.
