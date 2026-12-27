# PT11EQ2 · Dritter Vergleich mit abnehmbaren Cale-Gewichten

[Vorabplan und Korrektur](PT11EQ2_PLAN.md) · [R2-Auftrag](https://github.com/Griggelor/VibeWeights/actions/runs/52169680436) · [Workflow](../.github/workflows/pt11eq2-ask.yml) · [Rohdaten](evidence/pt11/utility11ep/probe.json) · [Zeiten und Prüfsummen](evidence/pt11/utility11ep/index.json)

**Kein allgemeiner Vorsprung.** Der unveränderte native R2-Eingang löst bei 144 Bit sechs neue Szenen, genau wie die lokale Wahl. Bei zwölf Fragen löst die lokale Wahl eine Szene mehr. R2 bleibt ein abnehmbarer Hinweisgeber für den Unterricht. Ein pauschaler Einsatz als Standardschicht ist durch die bisherigen Vergleiche nicht gerechtfertigt.

Drei KI-Autoren verfassten Backstube, Funk und Gipfel unabhängig voneinander nach dem bisherigen Format. Beim ersten mechanischen Trennen waren zwei fremde Unterrichtssätze identisch. Noch vor der ersten Auswertung ergänzten wir den zweiten um ein Wort. Die Reserve blieb unverändert. Der Prüfer leitet die drei vorgegebenen Rollenfolgen aus den sortierten Startklassen ab. Der gelernte Router kann den Sollwert nicht bestimmen. Beide früheren Gruppen lieferten danach in allen 576 lokalen Durchläufen die archivierten Werte.

| Verfahren | Treffer bei 144 Bit | Verbraucht | Fehlerkosten | Treffer bei 12 Fragen | Verbraucht |
|---|---:|---:|---:|---:|---:|
| Lokal mit Bestätigung | 6 | 141 Bit | 30 | 7 | 154 Bit |
| Bestätigung mit R2 | 6 | 143 Bit | 30 | 6 | 156 Bit |
| Permutierte R2-Prioritäten | 5 | 141 Bit | 31 | 5 | 154 Bit |
| Direkte Satzfragen | 6,31 | 143 Bit | 39,44 | 5,69 | 132 Bit |

16 Reihenfolgen je Arm auf denselben 36 neuen Szenen. Jeweils neun alte und 15 offene Kontrollen. Die drei bestätigenden Varianten ließen alle offenen Fälle frei und behielten alle alten Treffer. Sie erzeugten je Budget und Variante jeweils einen einzigen Modellstand über die 16 Reihenfolgen. Direkter Unterricht brachte im Bitvergleich im Mittel 1,625 falsche Themen und 0,8125 unbelegte Antworten. Die alte aktive Auswahl ohne Bestätigungsregel ergab sieben richtige, sieben falsche Themen und drei unbelegte Antworten. Der lokale Arm erfüllt das Kostenkriterium. Eine höhere Trefferausbeute je Bit als direkt erzielt er erst beim getrennten Aufrufvergleich.

Im numerischen Folgeversuch am ersten Start gelangen lokal und nativ bei 144 Bit je 144 von 864 lösbaren Rollenereignissen. 720 blieben offen. Beide beantworteten keines der 972 offenen Ereignisse. Bei zwölf Aufrufen gelangen lokal 168 und mit R2 144. Diese Wiederverwendungen sind keine unabhängigen neuen Szenen. Die ursprüngliche direkte EH3-Projektion mit 1/24 bleibt eine andere Aufgabe.

## Was tatsächlich ausgeführt wurde

Der [getestete Stand](https://github.com/Griggelor/VibeWeights/commit/75add7a110a41b8448fda0371c52ad02533c6645) lud in GitHub Actions den festgelegten Tokenizer und die Eingangsdatei herunter. 2.588.964.370 Byte in 8,88 Sekunden einschließlich Abruf. Die native Auslese verifizierte die Dateien, las für 154 Eingaben 234 Gewichtszeilen mit insgesamt 509.184 Byte Nutzdaten und ermittelte die Prioritäten. Python und NumPy, keine fremde Modelllaufzeit. Das Entfernen des Spenders erfolgte vor den Antworten. Der Prüfprozess lief ohne Lehrmaterial und ohne die Prioritäten. Die erneute Auswertung mit verändertem Hashstart war bytegleich. Die 288 lokalen Vergleichsläufe stimmten vollständig mit den zugehörigen Feldern des heruntergeladenen GitHub-Artefakts überein.

Der Unterricht über alle 16 Reihenfolgen bei 144 Bit dauerte lokal auf dem Runner 0,198 Sekunden, mit vorbereiteten R2-Hinweisen 0,209 und permutiert 0,206 Sekunden. Das sind Einzelmessungen ohne Vorbereitung, Abruf und Auswertung. Der gespeicherte EL-Verbund belegte bei diesem Budget lokal 836 Byte und nativ 830 Byte neben dem vorhandenen Empfänger. Die Daten enthalten keine Spendergewichte.

Über die drei Gruppen zusammen ergibt sich bei 144 Bit ein deskriptiver Gleichstand von jeweils 33/108 lokal und nativ, bei zwölf Aufrufen 34/108 gegenüber 33/108. Die Permutation erreicht jeweils 27/108. Die ersten beiden Gruppen sind bekanntes Material. Es handelt sich nicht um 108 unabhängige Blindentscheidungen. Weitere Arbeit an R2 soll den selektiven Zusatznutzen vor der Auslese schätzen und die Kosten des Abtrennens mitbewerten.
