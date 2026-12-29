# PT11FC · Gemeinsame Wiederaufnahme

[Plan](PT11FC_PLAN.md) · [Implementierung](../src/vibeweights/resume11fc.py) · [Messung](../scripts/resume11fc.py) · [Gegenproben](../tests/test_resume11fc.py) · [EX](PT11EX_RESULTS.md) · [EX2](PT11EX2_RESULTS.md)

**Ergebnis.** Ein optionaler Bewertungsstand überlebte einen isolierten Prozesswechsel. Der Widerruf entfernte gezielt das bewertete Mitglied. Bei vier Beiträgen wechselte der erste von alpha zu epsilon. Der anschließende Wechsel von origin entzog nur den zweiten Beitrag. Nach Widerruf des ersten blieben die beiden übrigen Beiträge mit je drei korrekten neuen Rollenabrufen erhalten. Das galt auch bei vertauschten Rollen. Die geschützte Population und der Weltbildkern bleiben unverändert.

## Vertrag

`Resume(registry, verify)` nutzt die geschützte EX-Datenbank. `read()` liefert die vollständige EX-Wiedergabe und höchstens eine abnehmbare Bewertung je Register. Die Antwortquelle bleibt `view.portfolio.branch.ask`. `bind(view, member, payload)` verlangt ein aktives Mitglied, eine abgeschlossene EX-Revision und 1 bis 1.048.576 Byte. Die zusätzliche SQLite-Tabelle entsteht beim ersten FC-Schreiben. Ihr Datensatz bindet Version, EX-Revision, Kettenspitze, Mitglied und Nutzdaten über eine Prüfsumme. Eine zurückgesetzte oder absichtlich neu geschriebene Hostdatenbank liegt außerhalb des Vertrags.

Der Host liefert die lokale reine Funktion `verify(portfolio, member, payload)`. Sie muss die fachliche Zuordnung einschließlich des eigenen Bewertungsstands prüfen und exakt `True` liefern. Sie läuft unter der Schreibsperre, auch beim erneuten Öffnen. Keine Rückrufe ins Register. Ablehnung oder `ValueError` führt beim Lesen zu `rejected`, eine geänderte EX-Basis zu `stale`. Beide liefern nur EX ohne Bewertungsbytes. Andere Verifiziererfehler brechen ab. `empty` bezeichnet den fehlenden, `verified` den angenommenen Kandidaten. Ein Defekt des EX-Journals bleibt fatal. Das isolierte Zurückspielen des vollständigen alten FC-Datensatzes in die vertrauenswürdige SQLite-Datei nach Abnehmen bei gleicher EX-Spitze machte die frühere Bewertung wieder lesbar. Für Schutz vor einem solchen Eingriff wäre ein externer Versionsanker erforderlich.

`detach(view)` löscht nur den Kandidaten. Der explizite Hostaufruf `withdraw(view)` entfernt genau das erneut geprüfte Mitglied und den Kandidaten in einer Transaktion. Kein automatischer Widerruf aus dem Inhalt. Ein neuer FC-Schreibvorgang erhöht die Version auch bei gleichbleibender EX-Spitze. Damit kann eine frühere Schreibabsicht nach Abnehmen und erneutem Binden desselben Inhalts nicht mehr wirken. Bei zwei konkurrierenden Bewertungen oder bei Korrektur gegen Widerruf gewann jeweils genau eine. Eine gezielte SQLite-Ausnahme nach der EX-Änderung vor Abschluss der FC-Änderung ließ beide alten Stände bestehen. EX reparierte beim nächsten Lesen die vorläufige Arbeitskopie.

`admit(view, raw, generations, replaces=...)` prüft die vom Host bei der Belegfreigabe festgehaltene vollständige Quellengeneration gegen EX. Es schreibt Auswahl und Aufnahme als zwei reguläre EX-Ereignisse in einer Transaktion und entfernt eine ältere Bewertung. Gegengeprüft wird die gesamte Aufnahmehistorie einschließlich früherer direkter EX-Aufnahmen. Training und Prüfungen bilden zwei getrennte, sortierte Zeilenmengen mit Vielfachheiten und Herkunft. Umordnen, eine andere abgeleitete Kopfkennung oder geänderte Linknummern allein erneuern keinen Beleg. Derselbe Inhalt bleibt auch nach einer tatsächlichen erneuten Erhebung gesperrt. Die strengere Regel verhindert die Wiederbelebung von Vorgänger und Nachfolger.

**Gegenprobe vor Übergabe.** Zunächst verglich FC die genauen Texte. Nach einem Widerruf und Neustart reichten „gelagert ton“ oder „ton ton gelagert“ anstelle von „ton gelagert“, um denselben Zweig zurückzubringen. EQ3 arbeitet hier mit Wortmengen. FC verwendet deshalb nur für das Kontextfeld der geprüften EQ3-Zeilen dieselbe Wortmenge. Hinweiswort, Antwort, Herkunft und Fokus bleiben separat erhalten. Die unabhängige Gegenprobe sowie vier Varianten in Lehr- und Prüfzeilen wurden anschließend gesperrt. Keine Übertragung auf Sprachaufgaben mit bedeutungstragender Wortfolge.

**Grenze.** EQ3 enthält keine Erhebungszeit. Für zuvor ungesehene oder geänderte Zeilen benötigt FC wahre Angaben zur Herkunft und der damals gültigen Generation. Eine neue Herkunftsangabe darf eine fachliche Korrektur sein. FC kann deren Wahrheitsgehalt nicht feststellen. Die Korrektur betrifft hier die Quelle in einem Beleg, keine nachträgliche Änderung des festen EX-Abstammungsplans. Der direkte EX-Zugang kennt die zusätzlichen FC-Aufnahmeregeln weiterhin nicht. Für deren Geltung müssen alle Freigaben über FC laufen. EX2 kann EX allein beschleunigen. FC prüft bei jedem Zugriff neu.

## Beobachtungen und Aufwand

Je Größe und Rollenbelegung ein Warmlauf und drei Messungen auf frischen Kopien, zusammen 24 Verläufe pro Skriptaufruf. Jeder Verlauf prüft EX, die EX2-Pfadwahl und den EU-Aufbau aus einer separat geführten Sollmenge sowie konkrete Antworten. Die Bewertung ist die vier Byte lange Transportkontrolle `hold`. Diese Messung prüft keine FA-Entscheidungsqualität. Die fachliche Prüfung durch den realen FA-Adapter ist separat zu bewerten.

Median in Millisekunden über sechs Beobachtungen bei Hash-Start 122. Öffnen umfasst ein neues Registerobjekt und vollständiges Lesen im laufenden Interpreter. Der isolierte Neustart ist ein eigener Funktionstest. Aufnahme fügt den letzten Beitrag hinzu. Korrektur ersetzt den ersten bei gleicher Größe. Quellenwechsel und Widerruf folgen danach, jeweils mit der bereits veränderten Historie.

| Anfänglich aktiv | Öffnen FC | EX lesen | EX2 Treffer | FC lesen | Aufnahme | Bewertung | Korrektur | Quelle | Widerruf |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 4,75 | 6,96 | 1,39 | 6,88 | 5,32 | 4,48 | 9,88 | 9,06 | 9,11 |
| 2 | 13,26 | 12,65 | 1,56 | 10,54 | 10,42 | 13,78 | 14,50 | 21,68 | 21,59 |
| 4 | 39,59 | 40,55 | 1,90 | 38,15 | 54,08 | 45,63 | 60,03 | 69,89 | 73,80 |

Dateigrößen in Byte nach dem ersten Binden, ursprüngliche Rollenbelegung. Die Nutzdaten sind bereits in der Datenbank enthalten. Kein Maß für den RAM-Höchststand.

| Aktiv | SQLite | EX-Arbeitskopie | Aktive EQ3-Belege zusammen | Bewertungsinhalt |
|---:|---:|---:|---:|---:|
| 1 | 12.288 | 2.665 | 962 | 4 |
| 2 | 12.288 | 4.156 | 1.941 | 4 |
| 4 | 20.480 | 7.147 | 3.904 | 4 |

Starke Streuung bei paralleler Rechnerlast. Für vier Mitglieder dauerte eine Korrektur 46,69 bis 194,55 ms, die Änderung der Quelle 48,23 bis 84,49 ms. Aktive Größe und Historie wuchsen gemeinsam. Kein isolierter Skalierungsnachweis und keine Beschleunigungszusage. Als nächster Vergleich eignen sich gleich lange Historien bei wechselnder aktiver Menge.

## Wiederholung

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=src:scripts:tests
python -m unittest test_registry11ex test_cached11ex2 test_resume11fc
set -o pipefail
PYTHONHASHSEED=7 python scripts/resume11fc.py | sha256sum
PYTHONHASHSEED=122 python scripts/resume11fc.py | sha256sum
```

Lokaler Teilbestand 456d433d mit FC, Linux, AMD EPYC 9V74, Python 3.12.16, SQLite 3.55.0. Vorab 31 EX/EX2-Tests in 3,896 s. Anschließend 44 Tests einschließlich 13 FC-Tests in 9,501 s, ohne Auslassungen, Warnungen oder Fehler. Sechs isolierte Änderungen im Arbeitsspeicher entfernten je eine Kontrolle für FC-Version, EX-Spitze, frühere Belege, Basiswechsel, Verifizierer oder Wortmengen. Alle sechs lösten die vorgesehene fehlgeschlagene Assertion aus. Beide Skriptläufe ergaben einschließlich Zeilenumbruch SHA-256 `f5a760932b978a46e8c1060bc75ee93907d16574053a66d52181fdc3cb45f02d`. Die Läufe 7 und 122 dauerten 24,980 und 18,669 s. Minimum, Median und Maximum je Operation gehen an stderr.

## Der kalibrierte FA-Kopf im EX-Verbund

[Adapter](../src/vibeweights/review11fc.py) · [Versuch](../scripts/review11fc.py) · [Tests](../tests/test_review11fc.py) · [FA-Kopf](evidence/pt11/assessment11fa/head11fa.json) · [Messbericht](evidence/pt11/assessment11fa/review11fc.json)

Der Adapter prüft den einzelnen Beleg gegen den Verbund, einschließlich Welt, Hinweiswort und aktiver Zeugen. Er bindet Fall, Beteiligte, Kopf und Entscheidung an die EX-Revision. Bei null Zusatzbudget wählt FA zwischen `hold` und `keep`. Für die offene Beanstandung wählte der Kopf in beiden Rollenbelegungen `hold`. Der neue Prozess rekonstruierte dieselbe Bewertung mit je 474 Byte und denselben Antworten. Die zwei bisherigen Buchungen blieben erhalten.

| Eingabe | Vorher | Zurückgestellt | Nach Mitgliedsentzug |
|---|---|---|---|
| ton | manager | offen | offen |
| rad | manager | manager | manager |
| ofen | assistant | assistant | assistant |
| ton rad | Konflikt | Konflikt | manager |

Im zweiten Lauf wechselten „manager“ und „assistant“ die Plätze. Sowohl das Abnehmen der Bewertung als auch die Rücknahme der Beanstandung mit `keep` stellten die ursprünglichen Antworten wieder her. Erst der ausdrückliche Mitgliedsentzug entfernt den Anker „ton“. Danach bestimmt „rad“ die gemeinsame Antwort.

**Herkunft und Rückfall.** Zunächst konnte eine ungeprüfte Herkunftsangabe die Wahl ändern. Maßgeblich sind die meldende Stelle delta und die Prüfstelle epsilon, unabhängig von den Lehrern alpha und gamma im FA-Fall. Eine gesonderte Gegenprobe mit demselben Kopf, Alter null, einer Nutzung, positiver früherer Rückmeldung und Quellenwerten 0 und 1 ergab bei getrennten Pfaden `hold` und bei indirekt gemeinsamem Vorfahren `keep`. Falsche Angaben in beiden Richtungen und unbekannte Stellen scheiterten beim Binden. Der Host verantwortet die Vollständigkeit des Herkunftsgraphen. `observe()` zeigt neben der Antwort den Status. Bei `rejected`, `stale` oder `empty` gilt die normale EX-Antwort. `ask()` allein zeigt diesen Rückfall nicht. Der Versuch belegt die Einbindung für zwei konstruierte Verläufe. Er misst keine allgemeine Bewertungsqualität.

Sechs Adaptertests bestanden lokal in 1,690 Sekunden ohne Warnung oder Auslassung. Beide Hash-Starts lieferten bytegleich den verlinkten Bericht.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=src:scripts
python -B -W error -m unittest tests.test_review11fc
set -eo pipefail
dir=docs/evidence/pt11/assessment11fa
for seed in 7 122; do
  PYTHONHASHSEED=$seed python -B -W error scripts/review11fc.py \
    --head "$dir/head11fa.json" \
    --expected 07e7bcf08131b2f0b5a4a3bb6c29d3268fb5b64413f75aab9d9838641d8eaf88 \
    | cmp - "$dir/review11fc.json"
done
```
