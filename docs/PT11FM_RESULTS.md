# PT11FM · Rückfragen am Rand der Zuständigkeit

[Vorabplan](PT11FM_PLAN.md) · [Modul](../src/vibeweights/clarify11fm.py) · [Messung](../scripts/clarify11fm.py) · [Tests](../tests/test_clarify11fm.py) · [Bericht](evidence/pt11/feedback11fk/clarify11fm.json) · [Nachzählung](evidence/pt11/feedback11fk/verify_clarify.py)

**Das vorab formulierte Ziel ist auf den konstruierten Fällen erreicht. Eine einfache Regel erzielt dasselbe Ergebnis mit weniger Unterricht.** Je Rollenbelegung gewinnt die gelernte Wahl gegenüber der besseren einheitlichen Frage drei richtige Zusagen. Gegenüber Weiternutzung verhindert sie sieben falsche Zusagen. Der Host kann die Frageform allerdings direkt vom beobachteten FH/FI-Pfad ableiten und spart dann 16 Lehrkontakte. Keine Aktivierung.

## Was wird gelernt?

Die Projektaufgabe ist die Klärung zweier verschiedener Wissenslücken. Die KI-Versuchsleitung gibt die Grammatik, zwei Frageschablonen, Szenen, Lehrpersonen und ihre Reaktionen vor. Der Lerner sieht je zwei Meldungen vom [FH](PT11FH_RESULTS.md)-Pfad `outside` und vom [FI](PT11FI_RESULTS.md)-Pfad `open_scope`. Er probiert beide Fragen aus und zählt je Pfad und Frage übereinstimmende, nicht leere Auskünfte. Ein gemeinsames Nein zählt als Klärung. Bei Gleichstand bleibt die Wahl offen. Das Umdrehen der Rückmeldungen im Test kehrt die Wahl um.

- Der echte FH-Leser enthält vier Stimmen zu „probe verlegt“. Er beantwortet auch „sichtung gelungen ofen“, obwohl er beide zusätzlichen Wörter nicht kennt. FM fragt für die kanonische Form „Ist der Vorgang in ‚ofen sichtung gelungen‘ mit der bestehenden Rolle vereinbar?“ Geprüft werden zwei Gegenstände und zwei Vorgänge in zwei Welten, darunter ein Bedeutungswechsel. Die Wortreihenfolge innerhalb des Paars bleibt verbindlich.
- Nach FC-Entzug und Bindung der FI-Gruppe fragt FM etwa „Ist ‚ton‘ in ‚rad ton‘ ohne eigene Zuständigkeit?“ Es prüft beide alten Anker in drei Kontexten. Nur im Fall einer bestätigten Bedeutungslosigkeit liest es die EX-Antwort nochmals in derselben Momentaufnahme. FI bleibt wirksam. Die experimentelle Freigabe gilt ausschließlich für diesen Kontext.
- Beide Lehrernamen lesen dieselbe simulierte Tabelle. Getrennte Vorfahren sind eine Hostangabe, eine empirische Unabhängigkeit ist damit nicht belegt. Beide beantworten die für ihre Aufgabe passende Frage fehlerfrei. Auf die andere geben sie keine Auskunft. Der Kontakt kostet trotzdem. Die Zuordnung von Frage und beobachtbarem Pfad ist im Experiment vollständig vorhersagbar. Die Klärung liefert unmittelbar das Erlaubnisbit. Der Lerner erzeugt weder freie Sprache noch neue Rollen.
- Der Unterricht zur Fragewahl nutzt „lesung erledigt“ und den Kontext „wind“. In der Prüfung wird eine neue Beziehung direkt erfragt und dann bei versetztem Kontextanker verwendet. Die Auswertung nutzt eigene Sollwerte. Es handelt sich um Transfer der Fragewahl und Wiederverwendung einer bezahlten Auskunft. Ein Nachweis, die Bedeutung eines nie erfragten Paares selbst zu erschließen, fehlt.

## Geltung und Gegenprobe

Die Fragewahl wird gelernt. Welche Aussage eine Freigabe tragen darf, ist als fachliche Regel vorgegeben. FH verlangt die Bestätigung der Beziehung beider Wörter, FI die Bestätigung der Bedeutungslosigkeit des früheren Ankers. Eine unpassende Frage bleibt bezahlbar und wird als Beleg aufgezeichnet. Ihre Antwort kann keine Rolle freigeben. Damit kennt die direkte Regel schon aus dem Geltungsbereich die richtige Frage.

Vor der Gegenprüfung genügten zwei Ja zur falschen Frage. Bei „ofen sichtung entfallen“ gab die Bestätigung allein zum Wort „sichtung“ die Rolle `assistant` frei. Bei „rad brennschale“ gab eine allgemeine Zustimmung zum Vorgang `manager` frei. Beide Gegenproben schlugen vor der Korrektur fehl und liefern nun `unconfirmed`. Das ursprüngliche Experiment konnte diesen Fehler nicht aufdecken, weil die Lehrertabelle auf unpassende Fragen immer leer antwortet.

FM erfasst nur einen Kontextanker am Rand und genau zwei weitere Wörter bei FH bzw. einen früheren Anker bei FI. Außerhalb dieser Grammatik bleibt der ursprüngliche Leser maßgeblich. So liefern „sichtung ofen entfallen“ und „ofen sichtung entfallen heute“ im ersten Versuch trotz fehlender Klärung `assistant` über `outside`. FM ist daher keine allgemeine Absicherung gegen falsche Zusagen.

## Ergebnisse je Rollenbelegung

Beide Belegungen liefern dieselben Anzahlen. Die zweite vertauscht Rollen, Freigaben und den bedeutungslosen Anker. Die Zellen geben **richtige / falsche Zusagen** an. Je Spalte ergeben sich entgangene Rollen und richtige Enthaltungen durch Subtraktion von der Sollzeile. Alle ausgegebenen Rollen stammen aus dem bestehenden Expertenpfad.

| Verfahren | Zwei fremde Wörter | Mehrdeutig | Neu besetzt | Altwort bedeutungslos | Gesamt |
|---|---:|---:|---:|---:|---:|
| Soll Rollen / Enthaltungen | 4 / 4 | 0 / 3 | 2 / 2 | 3 / 0 | 9 / 9 |
| Weiternutzung | 4 / 4 | 0 / 3 | 2 / 0 | 3 / 0 | 9 / 7 |
| Zurückstellen | 0 / 0 | 0 / 0 | 2 / 0 | 0 / 0 | 2 / 0 |
| Immer Vorgang | 4 / 0 | 0 / 0 | 2 / 0 | 0 / 0 | 6 / 0 |
| Immer Altwort | 0 / 0 | 0 / 0 | 2 / 0 | 3 / 0 | 5 / 0 |
| Gelernt oder direkte Regel | 4 / 0 | 0 / 0 | 2 / 0 | 3 / 0 | 9 / 0 |
| Auskünfte entzogen, widersprüchlich oder abhängig, jeweils | 0 / 0 | 0 / 0 | 2 / 0 | 0 / 0 | 2 / 0 |
| Beide unabhängig gemeldeten Stimmen falsch | 0 / 4 | 0 / 3 | 2 / 0 | 0 / 0 | 2 / 7 |

Die letzte Gegenprobe zeigt die Grenze der Prüfung. Gleiche Fehler trotz getrennt gemeldeter Herkunft bleiben unentdeckt. Gemeinsame gemeldete Vorfahren sperren die Freigabe auch bei zwei identischen falschen Antworten. 13 weitere Kontrollen je Belegung bleiben unverändert, darunter echte FH-Bestätigung, Ablehnung, offene Beziehung und Verneinung.

Nach Aufnahme des FI-Nachfolgers wird die bisherige Gruppe ungültig. Eine alte Auskunft zu „brennschale rad“ scheitert nach erneuter Bindung auch bei weiterhin fehlendem Anker. „ton rad“ und „ton ofen“ bleiben Konflikte, „ton morgen“ und „glasur draussen“ erhalten die neue Rolle. Alle vier Fälle benötigen keine Frage. Der Versuch prüft feste, frisch gelesene Gruppen und gleicht diese vier Ergebnisse gegen `Scope.observe` ab. Der Host hält Belegkennungen, Herkunft und Freigabe aktuell. Eine zurückgenommene Auskunft wird nicht mehr vorgelegt. Es gibt keinen externen Schutz gegen das erneute Vorlegen eines alten gültigen Zustands.

## Mehrkosten je Belegung

| Wahl | Unterrichtskontakte | Kontakte für neue Fragen | Belegbytes einschließlich Unterricht | Expertenaufrufe der 18 Ausgaben |
|---|---:|---:|---:|---:|
| Weiter oder zurückstellen | 0 | 0 | 0 | 16 |
| Immer Vorgang | 0 | 28 | 3.814 | 16 |
| Immer Altwort | 0 | 28 | 3.858 | 19 |
| Direkte Regel | 0 | 28 | 3.838 | 19 |
| Gelernt | 16 | 28 | 3.991 bzw. 3.995 | 19 |

14 Fragen mit je zwei Kontakten, davon sieben bestätigte Freigaben. Die Entscheidung für eine Frage nutzt zuvor beobachtete Pfade. Ausgewiesen sind die Expertenaufrufe bei der Anwendung einschließlich dreier zusätzlicher EX-Abfragen, ohne vorgeschaltete Erhebung, Kontrollen und Wiedergabe. Die Bytezahl summiert kanonische Auskünfte und ggf. Lernzeilen ohne separat vertraute Prüfsummen. Kein RAM- oder Laufzeitvergleich. Für alle Arme gleich sind die vorhandenen FH-Belege von 246 Byte und der FI-Nachfolger von 956 Byte mit vier Lehr- und vier Prüfzeilen. Keine Aussage zu realen Lehrkosten.

Die Tabelle rechnet jede Variante so ab, als liefe sie allein. Über beide Belegungen und alle zehn Varianten ergeben sich rechnerisch 608 Kontakte. Ein separater Zähler am simulierten Lehrer erfasste 424 tatsächliche Aufrufe, je 106 pro Name und Belegung. Pro Belegung teilt der Versuch 16 Unterrichtskontakte unter fünf Varianten und führt siebenmal 28 neue Kontakte aus. Die Rücknahme verwendet die Kosten des gelernten Arms und stellt keine neuen Fragen. Widerspruch und gleichgerichtete Fehler werden nach dem Abruf künstlich erzeugt.

## Nachbau

Lokaler Teilbestand cb32204d, [Vorabplan c0faf7a3](https://github.com/Griggelor/VibeWeights/commit/c0faf7a3), Linux, Python 3.12. Nach anfänglich fehlenden Modulen im Teilbestand bestanden die 21 FH/FI-Referenztests. Beide Rollenbelegungen liefen einzeln vor der Gesamtmessung.

```sh
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python -B -W error -m unittest test_context11fh test_scope11fi test_clarify11fm
PYTHONHASHSEED=118 python -B -W error scripts/clarify11fm.py > fm1.json
PYTHONHASHSEED=219 python -B -W error scripts/clarify11fm.py > fm2.json
sha256sum fm1.json fm2.json
```

Nach der Korrektur bestanden 29 Tests einschließlich acht neuer in 11,144 s ohne Auslassungen, Warnungen oder Abbrüche. Zwei Wiederholungen in 4,839 und 5,724 s ergaben denselben Bericht wie vor der Korrektur, mit jeweils vier isolierten Neustarts vor und nach Neubesetzung. Die Wiederaufnahme rekonstruiert FH und FI, prüft die gelernte Wahl und spielt die Auskünfte einschließlich der Rücknahme ohne Lehreraufruf oder Sollwerte ab. Je 35.553 Byte einschließlich Zeilenumbruch, SHA-256 `a209a6c67a7e0a888cdbb91123ed75df3e53bd921813d9bfa72e339b8d6d97df`. Eine getrennte Eigenprüfung ohne Projektimporte zählt anhand einer eigenen Falltabelle nach und erkennt 14 von 14 Mutationen auch unter `-O`.

Offen bleiben unabhängig menschlich erstellte Gruppen, fehlende oder irreführende Antworten auf beide Fragen und Fälle, in denen derselbe Pfad verschiedene Fragen erfordert. Die automatische Erkennung beliebiger mehrdeutiger Sätze ist nicht Gegenstand dieses Versuchs.
