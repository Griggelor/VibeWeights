# PT11FS · Wann lohnt sich eine dritte Stimme?

[Vorabplan](PT11FS_PLAN.md) im Commit 134b481b ab 7fa474bb · [Bewertung und Journal](../src/vibeweights/sources11fs.py) · [Lauf](../scripts/sources11fs.py) · [Tests](../tests/test_sources11fs.py) · [Daten](evidence/pt11/demand11fr/sources11fs.json) · [Gegenrechnung](evidence/pt11/demand11fr/verify_fs.py)

**Das Nettoziel ist erreicht. Die Nachfrage bei jedem Konflikt verhindert mehr Fehlzusagen.** Bei gleichbleibenden Namen gewinnt die gezielte Wahl 205 Punkte. Davon kommen 238 aus gesparten Ausgaben. Sie verliert fünf Treffer und lässt sieben zusätzliche Fehler durch. Bei wechselnden Namen gewinnt sie 186 Punkte und spart 217. Sie gewinnt einen Treffer und lässt acht zusätzliche Fehler durch. [FW](PT11FW_PLAN.md) prüft eine strengere Freigabe. Keine Aktivierung.

## Was wurde gelernt?

Der Projektinitiator verlangt abnehmbare Fähigkeiten bei geschütztem Kern. ChatGPT gab Aufgaben, Preise, Ausfälle, Qualitätswechsel, Prioren und Auswahlregel vor. Nur die Häufigkeiten aus früheren Starts beeinflussen die Schätzungen. Der Versuch entscheidet, ob eine vorhandene Antwort zählen soll. Er erzeugt keine neue Rolle. Die FG-Räte bleiben unverändert.

Alle vier FA-Lehrgruppen und drei FG-Profile ergeben auf 608–639 insgesamt 1.133 zurückgezogene Fälle mit 7.215 Anwendungen. 113 Fälle haben keine spätere Nutzung. Die Wahrheitswerte folgen wie in FL aus vorhandener Antwort und möglicher Bedeutungsänderung. Die Fallauswahl und Anwendungen wiederholen sich über Lehrgruppen. Die beiden Verläufe teilen diese Daten und sämtliche Urteilsziehungen. Die 32 Startdifferenzen sind aussagekräftiger als eine vermeintliche Stichprobe von 7.215 unabhängigen Antworten.

- Die beiden kostenlosen Quellen tauschen mit Wahrscheinlichkeit 0,23 je Start ihre Fehlerraten von 6 und 32 Prozent. Der zweite Name wechselt im zweiten Verlauf mit Wahrscheinlichkeit 0,16 auf eigener Spur. Die vier Namenswechsel und die sieben Qualitätswechsel fallen einmal zusammen. Kein Name verrät zuverlässig die aktuelle Qualität.
- Je Quelle 10 Prozent Ausfall. 208 Ersturteile fehlen, in zehn Fällen beide. Bei deklarierter Abhängigkeit kopiert die zweite verfügbare Stimme die erste und FG weist sie bei Überschneidung ab, insgesamt 148 Mal. Mit Wahrscheinlichkeit 0,045 trifft ein zusätzlicher gemeinsamer Fehler beide Stimmen. Unter anwesenden, zugelassenen Paaren irren 52 gemeinsam, davon elf mit gemeinsamer falscher Zusage. Auch zufällige Doppelirrtümer sind hier enthalten.
- Die dritte Stimme kostet gleichverteilt 1, 2 oder 4 Punkte. Sie fehlt mit Wahrscheinlichkeit 0,13 und irrt sonst mit Wahrscheinlichkeit 0,075. Nur die tatsächlich bezahlte Antwort geht ins jeweilige Verfahren ein. Der Simulator hält die mögliche Antwort für alle Arme identisch. Jede Regel erhält pro Start höchstens so viele Punkte wie Fälle. Die Konfliktregel kann alle 268 Widersprüche bezahlen.
- Die Lernregel schätzt aus den letzten vier geschlossenen Starts die Grundwahrscheinlichkeit der Richtigkeit (Startzählung 1 und 1), die bedingten Urteilswahrscheinlichkeiten (richtig zu falsch anfangs 4 zu 1 je Wahrheitsklasse, dritte Stimme 9 zu 1), die Verfügbarkeit (4 zu 1) und die mittlere Nachfrage (ein Vorabfall mit sechs Nutzungen). Bedingte Unabhängigkeit ist hier eine unvollkommene Annahme. Der Kopf lernt die dritte Stimme nur aus eigenen Käufen. Ein Ausfall ändert die Verfügbarkeit. Bei fehlenden Stimmen bleibt die bisherige Wahrscheinlichkeit maßgeblich.
- Für jede mögliche Antwort der dritten Quelle wird der erwartete Ertrag der besseren Entscheidung aus Schweigen und Zusage berechnet. Der Zugewinn gegenüber der Entscheidung ohne Kauf, multipliziert mit erwarteter Nutzung und Verfügbarkeit, muss den Preis übersteigen. Sinkender Zugewinn je Preispunkt bestimmt die Reihenfolge. Die Schwelle für eine Zusage liegt bei vier zu eins einschließlich Gleichheit. Die Ablation ohne Kauf verwendet dieselbe Schätzung vor der Zahlung. Der Konfliktarm verwendet dieselbe Rechnung mit seiner eigenen gekauften Vorgeschichte. Die Einzelwahl folgt jeweils der bisher genauesten Stimme, bei Gleichstand der ersten, und schweigt bei deren Ausfall. Die beiden festen Positionen dienen als rückblickende Diagnose.

## Ergebnisse

Erste Zahl je Zelle für gleichbleibende, zweite für wechselnde Namen. Netto ist richtig minus viermal falsch minus Ausgaben.

| Auswahl | Richtig | Falsch | Offen | Käufe | Davon Ausfälle | Preis | Netto |
|---|---:|---:|---:|---:|---:|---:|---:|
| Erwarteter Nutzen | 5158 / 5177 | 273 / 273 | 1784 / 1765 | 244 / 259 | 27 / 27 | 370 / 391 | 3696 / 3694 |
| Gleiche Schätzung ohne Kauf | 4697 / 4761 | 347 / 347 | 2171 / 2107 | 0 | 0 | 0 | 3309 / 3373 |
| Immer bei Konflikt | 5163 / 5176 | 266 / 265 | 1786 / 1774 | 268 | 42 | 608 | 3491 / 3508 |
| Beste bisher | 3791 / 3810 | 205 / 309 | 3219 / 3096 | 0 | 0 | 0 | 2971 / 2574 |
| Beste der letzten vier | 3812 / 3807 | 278 / 312 | 3125 / 3096 | 0 | 0 | 0 | 2700 / 2559 |
| Erste Position | 4060 | 392 | 2763 | 0 | 0 | 0 | 2492 |
| Zweite Position | 3782 | 186 | 3247 | 0 | 0 | 0 | 3038 |

Gegen die stärkste Kontrolle, jede Konfliktnachfrage, gewinnt die Auswahl an 19 bzw. 18 Starts und verliert an je 13. Die Abstände reichen von −95 bis +72 bzw. −95 bis +76. Ohne die zwei größten Vorteile bleiben +66 bzw. +43 gegen Konflikt, +235 bzw. +165 gegen die Ablation, +426 bzw. +687 gegen die gesamte Historie und +679 bzw. +702 gegen die jüngste Einzelwahl. Die zweite feste Position macht die wenigsten Fehler und lässt zugleich viele Anwendungen offen. Keine generelle Überlegenheit bei anderen Fehlerkosten.

## Bestätigter Stand

FG prüft die Bedeutung jedes Ereignisses. Für einen einzigen Fall aus Start 608 hält SQLite Ereignisse, Zwischenstände an Zweierpotenzen und die an Fall und feste Bewertung gebundene aktuelle Revision in einer Transaktion. Lesen rekonstruiert den letzten verfügbaren Zwischenstand mit Restereignissen und vergleicht den vollständigen FG-Zustand gegen den Hostanker. Die Prüfung umfasst die benötigten Daten, keine Hintergrundprüfung aller älteren redundanten Kopien.

| Revision | Summe aller FG-Vollkopien | Ereignisse | Zwischenstände | SQLite-Datei |
|---|---:|---:|---:|---:|
| 8 | 4870 | 272 | 2561 | 16384 |
| 64 | 89486 | 2231 | 7169 | 24576 |
| 128 | 302605 | 4539 | 11493 | 40960 |
| 256 | 1120273 | 9279 | 19917 | 53248 |

In Bytes. 29.196 Nutzbytes entsprechen 2,61 Prozent der summierten tatsächlich serialisierten Vollkopien. Gemessen sind bei SQLite die geschlossenen Dateien ohne temporäres Journal, Rat und externe Eingabedateien. Die Vollkopien sind eine Summe von Längen ohne Dateisystemblöcke oder eigenes SQLite. Der Speichergewinn sagt nichts über die Laufzeit aus. Die Integritätsprüfung liest weiterhin die ganze logische Geschichte.

Fünf frische Prozesse sehen pilot, offen, offen, pilot, pilot. Ein sechster beendet sich vor der Bestätigung von Revision 256 hart über einen SQLite-Trigger. Der nächste Prozess liest dieselbe Revision 255 und denselben Hash. Die gültige Rücknahme erzeugt dann Revision 256. Auch nach Löschen aller positiven Zwischenstände ergibt das reine Ereignisprotokoll denselben Zustand. Bei beschädigtem erforderlichem Zwischenstand scheitert die Ausgabe. Gemeinsames Zurücksetzen des Hostspeichers, Stromverlust und Persistenz des gesamten Lernverlaufs sind offen. Der Wiederanlauf nutzt eine feste FG-Kalibrierung.

## Nachbau und Gegenprobe

Unter den [FL-Umgebungsvariablen](PT11FL_RESULTS.md) lief `python -B -W error scripts/sources11fs.py` zuerst mit PYTHONHASHSEED 401 in 26,504 s. Die unabhängige Gegenprobe mit einem ausschließlich fehlenden Stimmenpaar im ersten Start brachte im zweiten die FL-Einzelwahl wegen fehlender Kalibrierung zum Abbruch. FS übergibt ihr nun nur vorhandene Stimmen und bewahrt leere Zeitabschnitte. Der Regressionstest umfasst vier aufeinanderfolgende leere Starts. Die Wiederholungen mit 802 und nach Auslagerung der gemeinsamen Fallauswahl für FW mit 401 (22,157 und 21,145 s) ergaben jeweils unverändert 24.146 Byte, SHA-256 `8ae30b07ef2e7122e2bfbb7224f24c7a938f98663fe6a7b2d138b1b2652c3327`. Sieben FS-Tests und 23 FG/FL-Tests bestanden in 3,589 s ohne Auslassungen.

`python -B -O -W error docs/evidence/pt11/demand11fr/verify_fs.py` prüft beide Verläufe und verwirft zwölf veränderte Berichte. Die Gegenrechnung erzeugt Stimmen, Käufe und Bewertungen aus den archivierten Zeilen (Start, schwache Position, Namensepoche, Fälle mit Gruppenindex, Wahrheit, Nutzungen). Sie rekonstruiert FG-Längen und Neustarthashes. Fallauswahl, Wahrheit, Nutzungen und tatsächliche Dateioperationen liefert nur der Hauptlauf. Der Prüfer plausibilisiert die SQLite-Größe und erhebt sie nicht selbst.
