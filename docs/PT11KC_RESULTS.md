# PT11KC · Geber einzeln weiterlernen lassen und frühere Verluste verfolgen

[Vorabplan](PT11KC_PLAN.md) · [Lokale Kommandozeile](../scripts/revision11kc.py) · [Revisionen](../src/vibeweights/revision11kc.py) · [Tests](../tests/test_revision11kc.py) · [Messung](../scripts/banking11kc.py) · [Archiv](evidence/pt11/utility11jy/kc.json) · [Prüfer](evidence/pt11/utility11jy/verify_kc.py) · [Auswertung](evidence/pt11/utility11jy/report_kc.py)

**Alle 52 lokalen Revisionen liefern dieselben Gewichte und Antworten wie der jeweilige Neuaufbau.** Nach weiterem Unterricht treffen beide Geber zusammen mit dem Empfänger 3.710 von 4.928 Entscheidungen richtig. Mit demselben lokalen Unterricht allein sind es 3.424. Gegenüber diesem Eigenstand werden 526 Antworten repariert und 240 vorher richtige Antworten falsch. Der Saldo beträgt bei einfachen, doppelten, vierfachen und fünffachen Verlustkosten +286, +46, −434 und −674.

## KC.1–2 · Werkzeug und Zuständigkeit

Die Erweiterung verwendet [JV](PT11JV_RESULTS.md) für Unterricht, anonyme Gewichte und isolierten Einsatz. KC verwaltet je lokaler Geberlinie genau ein aktuelles Paket oder einen Entzug. Eine neue Revision schreibt ein eigenes Ziel. Frühere Dateien bleiben bestehen. Der Empfänger führt die Inhaltskennungen auch nach einem Entzug fort. Das verhindert, dass dasselbe Paket in diesem Verlauf unter einer anderen Bezeichnung als neuer Geber zurückkehrt. Die Historie enthält frühere Kennungen, keine früheren Gewichtsmatrizen.

Der Vorgänger einer Linie bleibt bei einer Änderung der anderen Linie gültig. Wird derselbe Inhalt später ausdrücklich wiederhergestellt, erhält er einen neuen Vorgängertoken. Ein alter Änderungsauftrag mit der ersten Kennung passt dann nicht mehr. Das Vorgängertoken bindet das Ereignis der gewählten Linie einschließlich ihres Vorgängers und der lokalen Klassennamen. Es belegt weder die Identität eines Absenders noch die eines Empfängers. Ein Gebertoken bindet auch nicht den Startzustand des Empfängers. Identische Linienereignisse können deshalb bei zwei Empfängern mit denselben Klassennamen denselben Token ergeben. Wer zwei unterschiedliche Folgedateien aus einem alten Stand erzeugt, hat zwei getrennte Versuche. Es gibt keine zentrale, geräteübergreifende Versionskontrolle.

Die anonyme JV-Inhaltskennung ignoriert die Zeilenreihenfolge. Eine synthetische Gegenprobe vertauschte zwei Eigenklassen beim Wiederherstellen. Der erste Entwurf akzeptierte trotz anderer Vorhersagezuordnung die gleiche Paketkennung. KC bindet nun zusätzlich die geordneten Eigenzeilen und Namen. Der unveränderte Gegenfall wird zurückgewiesen. Die sortierte Kennung bleibt für die Kopienprüfung erforderlich.

## KC.3–5 · Welche Antworten sich ändern

Banking77 von PolyAI, dieselben 1.232 englischen Testanfragen wie [JS](PT11JS_RESULTS.md). Vier Auslosungen 80000–80003 des Trainings pro Revision, insgesamt jeweils 4.928 Anwendungen. Nach globaler Bereinigung identischer Merkmale je Klasse 32 verschiedene Trainingsfälle pro Auslosung. Zehn reserviert für A, zehn für B, zwölf für den Empfänger L. Die Zahl am Buchstaben bezeichnet den genutzten Anfang der jeweiligen Gruppe. B1 ist eine absichtlich stark verkürzte Neuschulung. Die Anfragen steuern keine Auswahl. Alle Zahlen beschreiben Entwicklung auf bekannten Daten.

Jede Zeile bezieht sich auf die angegebene Vorgängerzeile. Der Saldo ist die Zahl neu richtiger Antworten abzüglich der neu falschen Antworten zum jeweiligen Kostensatz. „Früh falsch“ zählt ab Stand 2 die dort gegenüber Stand 0 verlorenen Antworten, die im betrachteten Stand falsch sind. Dazu gehören Rückfälle nach zwischenzeitlicher Korrektur.

| Stand | Von | Aktive Gewichte | Richtig | Neu richtig | Neu falsch | 1× | 2× | 4× | 5× | Früh falsch |
|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | – | L4 | 2645 | – | – | – | – | – | – | – |
| 1 | 0 | L4 A4 | 3003 | 652 | 294 | +358 | +64 | −524 | −818 | – |
| 2 | 1 | L4 A4 B10 | 3393 | 506 | 116 | +390 | +274 | +42 | −74 | 204 |
| 3 | 2 | L4 A10 B10 | 3534 | 333 | 192 | +141 | −51 | −435 | −627 | 120 |
| 4 | 3 | L4 A10 B1 | 2900 | 177 | 811 | −634 | −1445 | −3067 | −3878 | 119 |
| 5 | 4 | L12 A10 B1 | 3220 | 585 | 265 | +320 | +55 | −475 | −740 | 122 |
| 6 | 5 | L12 A10 B10 | 3710 | 660 | 170 | +490 | +320 | −20 | −190 | 120 |
| 7 | 6 | L12 B10 | 3666 | 171 | 215 | −44 | −259 | −689 | −904 | 111 |
| 8 | 7 | L12 | 3424 | 202 | 444 | −242 | −686 | −1574 | −2018 | 82 |
| 9 | 6 | L12 A10 | 3619 | 163 | 254 | −91 | −345 | −853 | −1107 | 94 |
| 10 | 8 | L12 A10 | 3619 | 423 | 228 | +195 | −33 | −489 | −717 | 94 |
| 11 | 10 | L4 A10 | 3344 | 181 | 456 | −275 | −731 | −1643 | −2099 | 68 |
| 12 | 11 | L4 | 2645 | 133 | 832 | −699 | −1531 | −3195 | −4027 | 0 |

**Mehr Unterricht bei A hilft bei einfachen Fehlerkosten in allen vier Schulen** um 16, 30, 45 und 50 Treffer. Bei doppeltem Preis eines neuen Fehlers gewinnt nur die vierte Schule. Bei B gehen nach der Verkürzung in allen vier Schulen Treffer verloren. Der erneute Einsatz des früheren B-Pakets nach weiterem Eigenunterricht bringt 490 Treffer zurück. Das ist ein Vergleich zum unmittelbar vorherigen Stand mit L12 und B1. Der frühere Wechsel auf B1 fand bei L4 statt.

Von den 204 frühen Verlusten sind nach mehr Unterricht bei A noch 120 falsch. Der Wechsel auf B1 senkt die Zahl auf 119, obwohl 41 bereits reparierte Fälle wieder kippen. Ein stabiler Summenwert kann große Veränderungen der Einzelfälle verdecken. Beim letzten gemeinsamen Stand 6 sind 120 der 204 frühen Verluste falsch, davon 24 nach einer gerade wieder verlorenen richtigen Antwort. Auch nach Entzug beider Quellen sind 82 falsch, weil der eigene Unterricht inzwischen verändert wurde. Erst der Rückweg zu den identischen eigenen Gewichten stellt die anfänglichen Entscheidungen wieder her.

## KC.6–7 · Nachbau und Gegenprüfung

Mit Python 3.12.16 und NumPy 2.3.5 im Projektstamm. Das Banking-Verzeichnis enthält die unveränderten Dateien train.csv, test.csv und categories.json aus JS. Der Prüfer nutzt die unabhängige Merkmalsbildung und Zuordnung der [JS-Gegenrechnung](evidence/pt11/transfer11ji/verify_js.py). Er löst im Merkmalsraum, während JV hier im Beispielraum lernt. Er rekonstruiert aus den Dateien auch die Kennungen, Bytezahlen und Einzelentscheidungen. Die Auswertung allein benötigt keine Trainingsdaten.

```bash
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python -B -W error -m unittest test_revision11kc test_transfer11jv test_assignment11js test_intent11jo
python -B -O -W error -m unittest test_revision11kc
e=docs/evidence/pt11/utility11jy
d=$(mktemp -d)
python -I -B -W error scripts/banking11kc.py "$BANKING" > "$d/kc.json"
cmp "$d/kc.json" "$e/kc.json"
python -I -B -W error "$e/verify_kc.py" "$BANKING" "$d/kc.json"
python -I -S -B "$e/report_kc.py" "$d/kc.json"
```

**Messlauf.** In 370,671 s alle vier Schulen mit je 13 Revisionen abgeschlossen. Jede der 52 KC-Revisionen wurde per CLI neu eingelesen und als JV-Empfänger exportiert. Dieselben aktuellen Pakete in umgekehrter Reihenfolge in einen getrennt geladenen reinen JV-Empfänger übernommen. Empfängerdateien, jeweils beide Einsatzdateien und 64.064 Antworten stimmen bytegenau überein. Vier erneute Einreichungen des ersten A-Pakets unter anderer Linie wurden mit Status 3 abgewiesen. Die Stände 9 und 10 stimmen trotz unterschiedlicher Vorgeschichte in allen Einsatzentscheidungen überein, ebenso 0 und 12. Pro Geberpaket 841.235 Bytes, je Revision 842.295 bis 2.525.416 Bytes, Einsatz mit Tabelle 631.898 Bytes. Die Historie wächst mit jedem Übergang.

Das Archiv umfasst 225.872 Bytes, SHA-256 `8e0c43e8692283e1de5ddb09bd1b91c78c42badbb3d75c2c2b5904c37b298523`. Die separate Vorausrechnung in 32,870 s ergab denselben Hash. Die vollständige unabhängige Archivprüfung in 53,314 s bestätigte alle 64.064 Entscheidungen und erkannte neun von neun gezielten Änderungen. Die Tabelle wurde zusätzlich zeilenweise aus den archivierten Antworten geprüft.

**Lokale Gegenproben.** Die elf JV-Tests liefen vor dem KC-Test in 8,363 s. Die ersten sechs KC-Tests liefen normal in 4,911 s und optimiert in 3,834 s. Beim Ausbau auf acht KC-Tests wollte ein weiterer Test versehentlich eine vorhandene synthetische Eingabedatei als Ziel verwenden. Die CLI sperrte das korrekt. Der Testlauf hatte damit je einen Fehlschlag in 41 bzw. acht Tests in 26,473 bzw. 10,901 s. Nach Wahl eines freien Ziels bestanden 41 kombinierte Tests in 26,829 s und acht KC-Tests unter Optimierung in 16,192 s. Keine Auslassung, Warnung oder Zeitüberschreitung. Die Mengen überschneiden sich. Das nachfolgende Shell-Beispiel einschließlich Eigenneuschulung wurde zusätzlich mit zwei synthetischen Klassen ausgeführt und gab beide erwarteten Antworten zurück. Linux-Durchlauf. Der spätere Windows-Nachweis steht unten.

## KC.8 · Lokaler Einsatz und Grenzen

Für einen eigenen Versuch die Schritte `train` und `export` aus der [JV-Kurzanleitung](PT11JV_RESULTS.md#kurzer-lokaler-durchlauf) verwenden. Der reine Empfänger heißt hier local.json. Die Dateien first.jv und later.jv sind getrennte JV-Exporte derselben Schule aus zwei unterschiedlichen Lernständen. Das Beispiel nimmt beide nacheinander auf, entzieht die Quelle und stellt den ersten Beitrag ausdrücklich wieder her. Jede Ausgabe muss ein neues Ziel haben.

```bash
set -eu
kc() { python -I -B -W error scripts/revision11kc.py "$@"; }
vorgaenger() {
  kc status "$1" | python -I -c 'import json,sys; print(json.load(sys.stdin)[sys.argv[1]]["token"])' "$2"
}
kc init local.json s0
kc put s0 A new first.jv s1 --same-classes
kc put s1 A "$(vorgaenger s1 A)" later.jv s2 --same-classes
kc drop s2 A "$(vorgaenger s2 A)" s3
kc snapshot s3 clean.json
cmp local.json clean.json
kc put s3 A "$(vorgaenger s3 A)" first.jv s4 --same-classes --restore
kc compile s4 deploy
python -I -B scripts/transfer11jv.py predict deploy queries.jsonl
```

Für den vollständigen Ersatz des Eigenunterrichts `kc retrain s4 "$(vorgaenger s4 local)" more.jsonl s5` verwenden. Bei Rückkehr zu einem früheren Unterricht zusätzlich `--restore` angeben. Ein abgelehnter identischer Paketinhalt bei `put` ergibt Status 3. Ein Entzug bleibt in `status` mit leerem Inhalt und neuem Token sichtbar. Der JV-Schnappschuss dient dem Vergleich oder Einsatz. Ein Neuimport eines reinen Eigenstands als neuer KC-Versuch hat keine früheren Sperren.

Der Versuch setzt vertrauenswürdige lokale Dateien und denselben geschlossenen Klassensatz voraus. Andere Gewichte können weiterhin vom selben Ursprung stammen. Weder der lokale Linienname noch eine Prüfsumme belegt die Herkunft. Eine spätere Änderung entfernt keine ausgelagerten Pakete oder alten Einsatzordner. Die Fehlerkosten sind Rechenbeispiele. Vor einem Einsatz über das Labor hinaus bleiben Herkunft, vollständiger Widerruf und tolerierbare Verluste zu klären. Die aktive Population, der Weltbildkern und Cale werden nicht verwendet.

## Testpaket

Der [Paketbau](evidence/pt11/utility11jy/package_kc.py) erzeugt aus dem Projektstamm ein eigenständiges Quellarchiv. Das Ziel muss frei sein.

```bash
python -I -B -W error docs/evidence/pt11/utility11jy/package_kc.py VibeWeights-PT11KC.zip
```

Der Aufbau entpackt das Archiv in einen frischen Ordner und führt dort Selbsttest und Demo aus. Erst danach erhält das ZIP seinen endgültigen Namen. Nach eigenem Entpacken mit Python 3.12 und NumPy 2.3.5 unter Windows `Test.cmd` oder auf allen Systemen `python -I -B selftest.py` ausführen. Die elf unveränderten JV-Tests sind in den 41 Tests enthalten. Mit `python -I -B demo.py` den vollständigen Verlauf nachstellen. Die Demo hinterlässt elf aufeinanderfolgende KC-Revisionen in einem neuen temporären Arbeitsordner. Sie prüft auch die Gleichheit der zurückgenommenen Modelle und die Unterscheidbarkeit ihrer Verläufe. Sechs synthetische Eingabedateien, keine Banking-Anfragen. Python und NumPy sind nicht enthalten.

Linux-Nachbau einschließlich Demo in 82,537 s. Alle 41 Pakettests in 41,552 s bestanden. Die Demo gab Rot und Blau aus, wies die Kopie ab und bestätigte vier bytegleiche Vergleiche nach Entzug und Rückkehr. 27 Dateien, 89.719 Bytes, SHA-256 `cda6118e66cfc85b17bbc38d74469e08f9d5026eb09099dbf2887cab9756b231`. Eine zweite lokale Zusammenstellung ergab dieselbe Prüfsumme.

Auf [Windows](https://github.com/Griggelor/VibeWeights/actions/runs/53006253499) bestanden die 41 Tests vor und nach dem Entpacken, anschließend die Demo. Das heruntergeladene Archiv samt innerer ZIP-Datei wurde gegen beide Prüfsummen abgeglichen. Der erneute Bau mit dem gemeinsamen Paketwerkzeug ergibt unter Linux exakt dieselben 89.719 Bytes. Die aktuelle [KH-Ausgabe](PT11KH_RESULTS.md#gemeinsames-testpaket) enthält den KC-Versuch mit.
