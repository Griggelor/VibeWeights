# PT11FI · Offene Zuständigkeit nach Entzug

[Plan](PT11FI_PLAN.md) · [Implementierung](../src/vibeweights/scope11fi.py) · [Versuch](../scripts/scope11fi.py) · [Gegenproben](../tests/test_scope11fi.py) · [Ausgangspunkt FC](PT11FC_RESULTS.md) · [Messdaten](evidence/pt11/allocation11ff/scope11fi.json)

**Entscheidung.** Den Hinweis als abnehmbaren Versuch behalten. Nach einem Entzug hängt sein Nutzen davon ab, ob das frühere Wort noch eine eigenständige Bedeutung hat. Aus dem Entzug allein lässt sich das nicht entscheiden. Keine automatische Sperre oder Expertengründung. Die aktive Population und der geschützte Kern bleiben unverändert.

## Dieselben Fragen mit zwei Bedeutungen

Vor dem Entzug waren alle 32 Fragen Konflikte. Das gilt auch für „ton rad“ bei einer FC-Zurückstellung von „ton“. Erst der ausdrückliche FC-Entzug überlässt die Antwort „rad“. Pro Rollenbelegung wurden zwei alte Anker mit vier verbleibenden Ankern und zwei Wortvarianten kombiniert. Die zweite Rollenbelegung vertauschte die Zielrollen. Es sind konstruierte Varianten derselben acht Paare.

| Nach Entzug | Ungeklärt, falsche Zusagen | Altes Wort bedeutungslos, richtig | Dann verlorene Treffer | Enthaltungen |
|---|---:|---:|---:|---:|
| EX allein | 32 | 32 | 0 | 0 |
| FI mit offenem Hinweis | 0 | 0 | 32 | 32 |
| Nach ausdrücklicher Freigabe | 32 | 32 | 0 | 0 |

Die beiden Sollannahmen betreffen dieselben 32 Eingaben. Bei unbekannter Bedeutung ist Schweigen verlangt. Bei bedeutungslosem Altwort gilt die Antwort des verbleibenden Experten. Die 16 Kontrollen einschließlich Verneinung, aktiver Sperre und unbekanntem Kontext blieben gleich. FI unterdrückt die Ausgabe erst nach dem Aufruf. Es sparte keinen der 32 Expertenaufrufe.

**Teilweise neue Zuständigkeit.** Je Rollenbelegung lieferte der Versuchsaufbau vier zusätzliche Lehr- und vier getrennte Prüfzeilen mit anderen Kontexten als beim Vorgänger und bei der Auswertung. Zwei simulierte Lehrquellen und zwei davon getrennte Prüfer, teilweise dieselben Personenkennungen wie zuvor. Der Host wählte die Lektion. EQ bestimmte die neuen Anker „ton“ und „glasur“, EQ3 prüfte den Beleg, FC nahm ihn auf. Nach erneuter Bindung wurden „ton morgen“ wieder und „glasur draussen“ erstmals richtig beantwortet. „brennschale morgen“ blieb offen. Über beide Rollen entstanden 16 reguläre Konflikte, FI hielt die übrigen 16 Mischfragen offen. Beide alten EX-Buchungen blieben erhalten. Zusätzliche EQ3-Zeilen sind simulierte Belege außerhalb der EX-Abrechnung. Keine Messung realer Lehrkosten oder spontaner Spezialisierung.

## Gültigkeit und Wiederaufnahme

`Scope(reviews, withdrawn)` erwartet vom Host die aktuellen FC-Bewertungen sowie die ausdrücklich weiter offenen Belegkennungen. `bind(registry, previous)` ersetzt die gesamte Gruppe transaktional. Weglassen eines Eintrags gibt diesen frei, `detach` entfernt die Wirkung der gesamten Gruppe. Ohne FI bleibt EX direkt nutzbar. Es gibt keinen automatischen Eingriff nach einem EX-Schreibvorgang. Für durchgängige Kontrolle muss der Host vor der nächsten Ausgabe eine neue Gruppe binden.

- Das geprüfte EX-Journal muss den ausdrücklichen Entzug unter demselben Elternstand belegen. Quellenwechsel und Korrekturen allein erhalten keinen Hinweis. Aus dem rekonstruierten EQ3-Beleg bleiben nur starke, aktuell unbesetzte Anker. Frühere Antworten oder Vetos werden nicht wieder eingesetzt.
- Jede Bewertung verwendet den echten FC-Verifizierer mit Herkunft, Fall, Zeugen und archiviertem FA-Kopf. Beim Zusatzbudget null wurden „ton“ und „rad“ gleichzeitig zurückgestellt. Eine zurückgenommene Beanstandung gab gezielt „ton“ frei. Der FC-Einzelplatz und FI werden alternativ verwendet. Ein zwischenzeitliches Binden und Abnehmen am Einzelplatz macht den alten FI-Inhalt ungültig.
- `observe` liest frisch. `read` liefert eine Momentaufnahme für einen festen Stand. Nur `verified` und `empty` gestatten deren Antwort. `stale` und `rejected` sperren sie, beschädigte Daten führen zum Fehler. Ein bereits ausgegebener Schnappschuss aktualisiert sich nicht. Bei parallelen Schreibversuchen mit gleicher Ausgangsversion gewann genau einer. Ein erzwungener SQL-Abbruch ließ die alte Gruppe erhalten.
- Wie bei FC sind Hostdatei und Verifizierereingaben vertrauenswürdig. Zurücksetzen der Datenbank oder Entfernen der FI-Tabelle wird nicht durch einen externen Stand verhindert. Der Versuch betrifft den lexikalischen Abruf über `ask`. Er ändert weder direkte EX-Antworten noch den Satzpfad.

## Gleicher aktiver Bestand, längere Historie

Zwei identische aktive Belege mit zusammen 1.941 Byte und zwei Bewertungen. Ein dritter Beitrag wurde unterschiedlich oft korrigiert und anschließend entzogen. Alle drei Verläufe stimmten mit dem direkten EU-Neuaufbau überein. Jeweils ein neuer Python-Prozess rekonstruierte die Gruppe bei umgekehrter Eingabereihenfolge und lieferte dieselbe Prüfsumme, EX-Spitze, offene Anker und sechs Antworten samt Gründen.

Median in Millisekunden bei Hash-Start 122, je ein Warmlauf und drei Messungen. Öffnen bedeutet neues Registerobjekt im laufenden Interpreter. Dateigrößen in Byte nach dem Versuch, kein RAM-Höchststand.

| Korrekturen | EX-Revision | EX lesen | FI lesen | FI öffnen | FI neu binden | SQLite | Arbeitskopie | FI-Inhalt |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 11 | 15,40 | 30,08 | 30,76 | 30,20 | 20.480 | 5.734 | 1.142 |
| 4 | 19 | 66,24 | 76,78 | 90,00 | 93,56 | 28.672 | 12.218 | 1.142 |
| 16 | 43 | 198,12 | 204,05 | 191,21 | 205,64 | 69.632 | 31.670 | 1.143 |

FI-Lesen streute bei 16 Korrekturen von 192,49 bis 206,49 ms. Ein Öffnen bei vier Korrekturen dauerte 278,99 ms. Die vollständige EX-Wiedergabe wird bei jedem Zugriff teurer. Kein Geschwindigkeitsversprechen. Der nächste sinnvolle Vergleich wäre eine inkrementelle Prüfung mit identischen Antworten nach Unterbrechung und konkurrierender Änderung.

## Spätere Schreibprüfung

Die obigen Zeiten beziehen sich auf die erste FI-Fassung. Bei der integrierten Prüfung konnten ein stilles Überspringen der Freigabe und eine nachträgliche Änderung der Kurstabelle eine unzutreffende Bestätigung erzeugen. Die Schreiboperation prüft jetzt Gruppeninhalt, FC-Version und die vollständige EX-Zeile am Ende der Transaktion. Beide [zusätzlichen Gegenproben](COURSE11FF.md) bestehen. Der Messbericht bleibt bytegleich.

## Nachbau und Gegenproben

Lokaler Teilbestand ac5375ba mit FI nach Plan d3d8f7fb. Linux, AMD EPYC 9V74, Python 3.12.16, SQLite 3.55.0. Vorab sechs FC-Adaptertests in 1,103 s. Abschließend 63 Tests einschließlich 13 FI-Tests in 5,986 s, ohne Warnungen, Fehler oder Auslassungen. Zwei Messläufe in 10,396 und 10,662 s, bytegleich einschließlich Zeilenumbruch. Zeiten gehen separat an stderr.

Sechs isolierte Änderungen im Speicher entfernten jeweils die Ankersperre, die Bewertungswirkung, die Herkunftsprüfung, die Berücksichtigung neuer Anker, die Grenze des Elternstands oder die FC-Versionsbindung. Anfangs verdeckte eine spätere Prüfung des Elternbelegs die fehlende frühe Grenze. Der präzisierte Test prüft nun den ersten Ablehnungsgrund. Alle sechs Änderungen lösten anschließend den vorgesehenen Fehler aus.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=src:scripts:tests
set -eo pipefail
python -B -W error -m unittest test_registry11ex test_cached11ex2 test_resume11fc test_review11fc test_scope11fi
for seed in 7 122; do
  PYTHONHASHSEED=$seed python -B -W error scripts/scope11fi.py | sha256sum
done
```

SHA-256 `6089cb6083dc1c6cc6893a334369df26754b1532658eebb21f53d6e54eed2588`.
