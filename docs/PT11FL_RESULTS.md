# PT11FL · Welche Stimme behält bei einem Wechsel recht?

[Vorabplan](PT11FL_PLAN.md) · [Bewertung und Wiederherstellung](../src/vibeweights/adapt11fl.py) · [Versuch](../scripts/adapt11fl.py) · [Tests](../tests/test_adapt11fl.py) · [Rohdaten](evidence/pt11/feedback11fk/adapt11fl.json) · [Gegenrechnung](evidence/pt11/feedback11fk/verify_sources.py)

**Hauptziel verfehlt.** Über alle 16 Starts liegt die gleitende FG-Bewertung 63 Punkte hinter der über die gesamte Vorgeschichte besten Quelle und 44 vor der besten der letzten vier Starts. Auch nach Ausschluss der ersten vier Starts bleiben diese Abstände bestehen. Frühe Reaktionen helfen bei einigen Wechseln, spätes Umschalten kostet bei anderen mehr.

## Vergleich unter gleichen Bedingungen

Ausgang cb32204d, Vorabplan c0faf7a3. ChatGPT hat den Versuchsaufbau, den Stimmenwechsel und die Preise für das vom Projektinitiator verfolgte Forschungsziel vorgegeben. Nur die Häufigkeiten und daraus folgenden Entscheidungen entstehen aus der beobachteten Vorgeschichte. Keine Änderung am Rat oder an der aktiven Population. FG erzeugt mit den vier Lehrgruppen auf Starts 448–463 insgesamt 64 Räte. Der Versuch verwendet die zurückgezogenen Fälle aus den Profilen routine, fault und shift. Das sind 690 Fälle mit 4.121 späteren Anwendungen je Verlauf, einschließlich Wiederholungen verwandter Aufgaben. Die 690 Fälle umfassen nur 95 verschiedene Kombinationen aus Start, Welt und Fragewort. FG verwendet je Kombination dieselben Zufallsziehungen in mehreren Lehrgruppen und Profilen. 60 Fälle haben keine spätere Anwendung. Auch sie liefern Rückmeldungen zur Kalibrierung und können eine bezahlte Frage auslösen. Die drei Verläufe teilen Fälle und Zufallsziehungen. Sie sind keine unabhängigen Wiederholungen.

Bei jeder neuen Startnummer werden alle Bewertungen eingefroren. Erst danach liefern die simulierten Fälle Rückmeldungen für den nächsten Start. Beide Stimmen kosten gleich viel, hier null. Ihre Fehlerwahrscheinlichkeiten wechseln alle vier Starts zwischen 7 und 31 Prozent. Die Einzelwahl verwendet die bisherige ungewichtete Trefferquote pro Quelle und folgt bei Gleichstand der ersten. Der adaptive Kopf kombiniert wie [FG](PT11FG_RESULTS.md) die mit Eins geglätteten bedingten Häufigkeiten der letzten vier Starts. Unter einem Chancenverhältnis von vier zu eins setzt er aus. Am Anfang gilt für ihn die erste Stimme. Er liest in jedem Fall die wieder eingelesene FG-Zeitlinie über `Timeline.ask`. Die Kontrollarme lesen dieselben aktiven Stimmen. Die bezahlte Alternative fragt nur bei Widerspruch einmal pro Fall fehlerfrei nach. Jede Frage kostet einen Punkt unabhängig vom späteren Bedarf. Bei Einigkeit folgt sie beiden Stimmen. Kein Verfahren ersetzt den Inhalt der ursprünglichen Antwort.

| Durchgehende Identitäten | Richtig | Falsch | Offen | Fragen | Netto | Netto ab 452 |
|---|---:|---:|---:|---:|---:|---:|
| Erste Quelle | 3.180 | 45 | 896 | 0 | 3.000 | 1.728 |
| Beste bisher | 3.180 | 45 | 896 | 0 | 3.000 | 1.728 |
| Beste der letzten vier Starts | 3.025 | 33 | 1.063 | 0 | 2.893 | 1.621 |
| Gleitender FG-Kopf | 3.069 | 33 | 1.019 | 0 | 2.937 | 1.665 |
| Bezahlte Klärung | 3.603 | 0 | 518 | 219 | 3.384 | 2.182 |

Netto ist richtig minus viermal falsch minus Fragen. Die Wahl nach der gesamten Vorgeschichte bleibt im ersten Verlauf durchgehend bei der ersten Quelle. Die jüngste Einzelwahl schaltet bei 455, 458 und 461 um. Der gleitende Kopf gewinnt gegen die gesamte Vorgeschichte vier Starts, verliert drei und erreicht neun Gleichstände. Allein Start 457 kostet 136 Punkte. Am stärksten hilft die perfekte Nachfrage bei 460 mit 359 statt 92 Punkten. Über alle Starts läge der Gleichstand der bezahlten Variante mit der besten bisherigen Quelle bei 603/219 ≈ 2,75 Punkten je Frage. Fehlerfreiheit der Nachfrage ist eine günstige Annahme. Die beiden Stimmen irren in zwölf Fällen gemeinsam. Alle zwölf lehnen eine richtige Rolle ab. Sechs dieser Fälle kosten zusammen 30 spätere Anwendungen, die anderen sechs bleiben ohne Nachfrage nach der Rolle. Gemeinsame fälschliche Bestätigungen kamen nicht vor. Das erklärt die null durchgelassenen Fehler in diesem Versuch.

**Unbekannte zweite Quelle ab 456.** Das neue Kennzeichen trägt im ersten Start den neutralen Faktor eins zur FG-Bewertung bei. Beim kostenpflichtigen Vergleich kann auch dieser Widerspruch eine Klärung auslösen. Ab 457 beeinflussen echte Rückmeldungen zur neuen Stimme die Kalibrierung. Die übrigen Bedingungen einschließlich Stimmqualität bleiben identisch.

| Neuer Name | Richtig | Falsch | Offen | Netto | Netto ab 452 |
|---|---:|---:|---:|---:|---:|
| Beste bisher | 3.205 | 33 | 883 | 3.073 | 1.801 |
| Beste der letzten vier Starts | 3.173 | 33 | 915 | 3.041 | 1.769 |
| Gleitender FG-Kopf | 3.217 | 33 | 871 | 3.085 | 1.813 |

Erste Quelle und bezahlte Klärung bleiben unverändert. Die 148 zusätzlichen Punkte des adaptiven Kopfes gegenüber durchgehenden Identitäten entstehen vollständig bei 456 und 457. Der neue Name entfernt genau beim Qualitätswechsel die frühere gute Bewertung. Daraus folgt kein allgemeiner Vorteil unkalibrierter Stimmen.

**Gemeinsame Herkunft.** Im dritten Verlauf lehnt FG 690 zusätzliche Berichte einer Schwesterquelle ab. Die Ablehnung wegen Überschneidung wird vor dem Lernen und der Auswertung verlangt. Alle Zähler und Entscheidungen entsprechen dem ersten Verlauf. Falsche Herkunftsangaben des Hosts sind nicht abgedeckt.

## Neustart und Kosten der Wiederherstellung

Ein Fall aus Start 449 mit der Kalibrierung aus 448 durchläuft 127 erneute Beanstandungen derselben Quelle und eine Rücknahme. Vier frische Prozesse lesen über `Vault.ask` jeweils den aktuellen SQLite-Anker. Die Folge ist doctor, offen, doctor, doctor. Die letzte Antwort folgt auf eine Wiederherstellung. Ein unterdrücktes SQLite-Update hinterlässt zuvor eine weitere, ungebuchte Kopie. Der Versuch verschiebt anschließend die aktuelle Arbeitskopie. Ohne diese Datei verweigert FG das Lesen. Eine ältere, eine beschädigte und die ungebuchte neuere Kopie scheitern bei der Wiederherstellung. Nur die losen Bytes der aktuellen Revision werden akzeptiert. Eine verspätete Meldung bleibt danach wirkungslos.

| Revision | Aktuelle Datei in Bytes | Alle Arbeitskopien in Bytes |
|---|---:|---:|
| 0 | 426 | 426 |
| 8 | 657 | 4.870 |
| 32 | 1.376 | 29.614 |
| 64 | 2.336 | 89.486 |
| 128 | 4.328 | 302.609 |
| 128 nach Wiederherstellung | 4.328 | 306.971 |

Alle Revisionen enthalten die vollständige Vorgeschichte. Bei vergleichbar großen Ereignissen wachsen die aufbewahrten Nutzdaten deshalb ungefähr quadratisch. Die letzte Zeile enthält 4.362 Byte für den ungebuchten Nachfolger. Außerhalb des Arbeitsverzeichnisses bleiben 4.328 Byte lose erhalten. Gemessen sind Dateilängen ohne Dateisystemblöcke, SQLite, Rat und Prozessspeicher. Die Wiederherstellung benötigt einen intakten Hostanker und eine exakte Kopie. Sie löscht keine Dateien und überschreibt keine beschädigte Zieldatei. Ein gemeinsames Zurücksetzen beider Speicher und Stromausfälle wurden nicht geprüft. Die Neustartprobe belegt eine einzelne eingefrorene Bewertung. Das Online-Lernprotokoll selbst wurde im Arbeitsspeicher geführt.

## Nachbau und Folgerung

Mit `PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F` als Umgebungsvariablen liefen `python -B -W error scripts/adapt11fl.py` mit PYTHONHASHSEED 401 und 802 in 13,113 und 15,634 Sekunden. Beide JSON-Ausgaben einschließlich Zeilenumbruch sind bytegleich, 157.369 Bytes, SHA-256 `3c52ca2459dc8649789af1db5f8bfb57f7be850bbf6866dd5460e5aa729176db`. Sechs Tests über `python -B -W error -m unittest -v test_adapt11fl` bestanden in 2,613 Sekunden ohne Auslassungen. Der separate Prüfer berechnet unter `-O` Nachfrage, simulierte Stimmen, Häufigkeiten, Entscheidungen mit rationaler Arithmetik, Kosten, Journalgrößen und Neustartanker nach. Er erkennt zwölf gezielte Mutationen. Er setzt die aufgezeichnete Fallauswahl und ursprünglichen Urteilsergebnisse voraus. Nur der erneute Hauptlauf erzeugt die Räte und übt die Speicherzugriffe aus.

**Nachprüfung der exakten Vierergrenze.** Die unabhängige Gegenprüfung fand außerhalb der Hauptfälle einen Fehler in FG. Auf stable/216/routine mit vier richtigen und vier falschen Kalibrierungsfällen und je Quelle den Zählwerten (4, 0, 3, 1) ergibt sich für zwei Bestätigungen exakt 1 × 2 × 2 = 4. Die Summe gerundeter Logarithmen lag knapp unter der Schwelle. Der [Regressionstest](../tests/test_reopen11fg.py) erhielt vor der Änderung offen statt doctor. [FG](../src/vibeweights/reopen11fg.py) vergleicht jetzt ganzzahlige Produkte. Derselbe Test besteht bei Gleichstand und beidseits der Grenze. Alle 23 FG-/FL-Tests bestanden in 10,908 Sekunden. Die parallelen Wiederholungen von FG (Hash-Start 401, 34,319 Sekunden) und FL (802, 23,875 Sekunden) ergaben unverändert die archivierten SHA-256-Werte `13d5c703329c6cdd31adf2687fe647a2f2696d1eaedcc8cdc71b670a50aa8ab7` und `3c52ca2459dc8649789af1db5f8bfb57f7be850bbf6866dd5460e5aa729176db`. Laufzeiten unter gleichzeitiger Last sind kein Leistungsvergleich.

Als Nächstes lohnt ein Vergleich mit unterschiedlich teuren, fehlbaren Rückfragen und unabhängig vom Identitätswechsel ausgelösten Qualitätswechseln. Die einzige feste Wechselfolge rechtfertigt keine Produktivaktivierung.
