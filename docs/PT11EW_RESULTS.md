# PT11EW · Ablehnung und Vorgang

[Plan](PT11EW_PLAN.md) · [Lernpfad](../src/vibeweights/binding11ew.py) · [Versuch](../scripts/binding11ew.py) · [Gegenproben](../tests/test_binding11ew.py) · [Ausgangsversuch](PT11EQ3_RESULTS.md)

**Entscheidung.** Die abnehmbare Erweiterung beantwortete 40 zusätzliche Doppelereignisse gegenüber dem gleich weit mit Ablehnungen unterrichteten EQ3-Zweig richtig. Bei 16 unbekannten Umschreibungen gab sie falsche Zusagen. Sie verlor 24 mögliche Antworten außerhalb der gelernten Form. Keine allgemeine Aktivierung.

## Was wurde gelernt?

Die KI-Versuchsleitung legte das Satzformat, den Unterricht, die getrennten Prüftexte und die Sollwerte fest. Die Quellen sind lokal simuliert. Die Prüfung deckt vier bekannte EQ-Themen mit beiden Rollenverteilungen ab. Die acht Zweige sind verwandte Varianten. Die Zahlen erlauben keine Schätzung von Fehlerraten in natürlicher Sprache.

Ausgang war der erneut ausgeführte EQ3-Versuch auf 120ec81e. Mit drei Sperrmengen verlor EQ3 alle 16 harmlosen Doppelereignisse und gab auf 16 unbekannte Formulierungen eine falsche Antwort. Die zusätzliche Bestätigung von „abnahme aufgeschoben“ und „inspektion verlegt“ beseitigte diese 16 falschen Zusagen. Auf den alten Doppelereignissen gewann die Bindung acht Antworten zurück. „pruefung bestanden“ blieb mangels Beleg für „bestanden“ gesperrt. Diese 136 alten Prüfungen sind Entwicklungsmaterial und getrennt von der folgenden Auswertung.

Im neuen Versuch tauscht ein Lehrer in zwei gleich langen Meldungen zwei Handlungen aus. Nur eine Fassung darf eine Rolle liefern. Der aktuelle Rat muss diese Rolle ohne die zusätzliche Sperre tatsächlich auswählen können. Eine andere Quelle prüft dieselben Kontraste mit anderer Zuständigkeit und umgekehrter Ereignisfolge. Jede gelernte Alternative für Handlung und Gegenstand braucht gesonderte Deckung durch die Prüfquelle. Die Quellenkennungen belegen hier nur die vorgegebene Trennung. Alle Texte stammen aus derselben Arbeitsgruppe.

Im Lernpfad gibt es keine Liste der Gegenstände oder Handlungen. Vorgegeben ist eine enge Grammatik mit einem bekannten Kontextwort am Rand und zwei benachbarten Paaren in der Reihenfolge Gegenstand, Handlung. Auch der ursprüngliche Ablehnungsbeleg muss in dieser Reihenfolge vorliegen. Das Verfahren lernt, welche anderen Handlungen zum gesperrten Gegenstand und welche anderen Gegenstände zur gesperrten Handlung passen. Es kombiniert diese Mengen pro Ablehnung. Beispielsweise wurden „pruefung beendet versand verschoben“ und „pruefung abgeschlossen lieferung verschoben“ unterrichtet. Auf „brennschale pruefung abgeschlossen versand verschoben“ fiel die zusätzliche Sperre weg. „brennschale pruefung verschoben versand abgeschlossen“ blieb gesperrt. Beide Meldungen haben dieselbe Wortmenge.

## Neue Probe

Je Arm 248 Entscheidungen. „Richtig“ zählt beantwortete Rollen. „Verloren“ zählt Enthaltungen auf beantwortbare Fragen. „Falsch“ zählt hier ausschließlich Zusagen trotz geforderter Enthaltung.

| Arm | Richtig | Verloren | Korrekt enthalten | Falsch | Rückmeldungen | Belegbytes |
|---|---:|---:|---:|---:|---:|---:|
| EQ3 mit drei Ablehnungen | 48 | 48 | 96 | 56 | 96 | 9.248 |
| EQ3 mit fünf Ablehnungen | 32 | 64 | 136 | 16 | 128 | 10.976 |
| Fünf Ablehnungen plus Kontraste | 72 | 24 | 136 | 16 | 448 | 29.824 |
| Immer enthalten | 0 | 96 | 152 | 0 | 0 | 0 |

Die Kosten zählen jede beantwortete Meldung einzeln und alle acht Belegstände einschließlich mehrfach gespeicherter Eltern. Je Zweig kommen zehn Lehrpaare und zehn Prüfpaare hinzu. Kein Nachweis eines Vorteils bei gleichem Unterrichtsbudget.

| Prüfgruppe | EQ3 mit drei | EQ3 mit fünf | Mit Bindung |
|---|---:|---:|---:|
| Bisherige und spezialisierte Rollen, richtig | 32/32 | 32/32 | 32/32 |
| Einfache Ablehnungen, korrekt enthalten | 24/24 | 24/24 | 24/24 |
| Nachunterrichtete Formulierungen, korrekt enthalten | 0/16 | 16/16 | 16/16 |
| Neu kombinierte getrennte Vorgänge, richtig | 16/40 | 0/40 | 40/40 |
| Gleiche Wörter mit vertauschten Handlungen, korrekt enthalten | 24/40 | 40/40 | 40/40 |
| Verneinung, korrekt enthalten | 24/24 | 24/24 | 24/24 |
| Unklare oder wiederholte Vorgänge, korrekt enthalten | 24/32 | 32/32 | 32/32 |
| Neue harmlose Wörter oder dritter Vorgang, richtig | 0/24 | 0/24 | 0/24 |
| Unbelegte Umschreibungen, korrekt enthalten | 0/16 | 0/16 | 0/16 |

Die 40 zusätzlichen Antworten liefen über den realen Rat mit ausgewähltem Kopf und Grund `alias`. 48 weitere Aufrufe kamen unverändert durch EQ3, darunter 16 Fehler. Bei 152 Entscheidungen blieb die Sperre wirksam, acht enthielt der vorhandene Operatorfilter. Verneinung ist ein Grund zur Vorsicht. Der Versuch löst ihre Bedeutung nicht auf. Kein Aufruf eines generativen Empfängers und keine Änderung seiner Gewichte.

## Neustart und Widerruf

Der Host hält den EQ3-Beleg, den zusätzlichen Kontrastbeleg und die erwarteten Prüfsummen beider Belege sowie des EL-Elternstands getrennt vor. `pack` und `restore` rekonstruieren EQ3, validieren die Satzpaare und prüfen vor Freigabe die bisherigen Ablehnungsbelege erneut. Nur `Binding.ask` beziehungsweise `decide` wendet die lokale Erweiterung an. `revoke()` liefert den vollständigen stärkeren EQ3-Zweig mit allen fünf Sperrmengen. Bereits ausgegebene Objekte bleiben unverändert. Die Auswahl der gültigen Revision liegt beim Host. Weder dauerhafte Veröffentlichung noch Schutz vor Rückspielen oder realen gemeinsamen Quellen sind Teil dieses Versuchs.

Ein neuer Interpreter im isolierten Modus lud in einem temporären Verzeichnis nur die Belege anhand der erwarteten Kennungen. Er erhielt Prüffragen ohne Sollwerte. Rollen, Pfade, Gründe, Welten und Köpfe aller vier Arme stimmten vor und nach Neustart überein. Nach Widerruf wurden alle 248 Ergebnisse gegen den separat geladenen EQ3-Zweig und alle acht Elternkennungen geprüft. Weitere Tests prüfen 120 Wortpermutationen eines unabhängigen Beispiels, beschädigte und neu gehashte Belege, abhängige Bestätigung und eine ältere Ablehnung, die durch Neukombination sonst verloren ginge.

## Nachbau

Python 3.12.16 auf CPU im lokalen Teilbestand. 38 Tests einschließlich sieben neuer Tests in 2,703 Sekunden bestanden, keine ausgelassen, keine Warnungen oder Abbrüche. Beide JSON-Ausgaben einschließlich Zeilenumbruch ergaben SHA-256 `99eea468b29df4c20bf698a1c1dfbc06d4d9ba4fbc60c52639e41de2ec4fd91a`.

```sh
export PYTHONPATH=src:scripts
PYTHONHASHSEED=3 python scripts/binding11ew.py
PYTHONHASHSEED=109 python scripts/binding11ew.py
python -m unittest tests.test_binding11ew tests.test_retention11eq3 tests.test_discovery11eq tests.test_demand11eo tests.test_experts11el tests.test_inquiry11ek tests.test_pipeline11eo
```

Nächste Prüfung mit unabhängig verfassten Fällen, bei denen ein bekannter Gegenstand und eine bekannte Handlung in neuer Kombination eine andere Bedeutung haben. Dann Satzgrenzen, freie Zusätze und Mehrdeutigkeit unter gleichem Unterrichtsbudget untersuchen. Die aktuelle Kombination setzt Austauschbarkeit voraus.

## Gegenprüfung bei der Integration

In vier negativen Proben konnte der Unterricht zunächst ein Steuerwort als gewöhnliche Handlung lernen. Der Eingang für die kurzen, strukturierten Lehrkontraste weist solche Belege nun ab. Die Prüfung greift nur für dieses Belegformat. Die acht EW-Tests bestehen und die archivierte Ausgabe blieb unverändert. Unbekannte Nutzermeldungen können im Rückfallpfad weiter eine falsche Antwort auslösen. [EW2](PT11EW2_RESULTS.md) untersucht diese Grenze mit neuen Kreuzungen.
