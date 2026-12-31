# PT11IZ · Wann zählen mehrere Geber als eine Stimme?

[Vorabstand](https://github.com/Griggelor/VibeWeights/commit/a8a40632) · [Plan](PT11IZ_PLAN.md) · [Regel](../src/vibeweights/crowd11iz.py) · [Messlauf](../scripts/crowd11iz.py) · [Tests](../tests/test_crowd11iz.py) · [Belege](evidence/pt11/source11is/iz.json) · [Nachrechner](evidence/pt11/source11is/verify_iz.py)

**Identische Zeilen nur einmal zu zählen besteht die Kopienprüfung.** Zwei zusätzliche Kopien einer falschen Stimme kosten IS 211 bzw. 188 vollständige Dreier. Die neue Regel verhindert diesen Verlust exakt. Bei drei verschiedenen Beiträgen aus einer gemeinsamen Quelle hängt ihr Nutzen von deren Qualität ab. Mit einer falschen Gruppe gewinnt sie gegenüber IS 184 bzw. 159 Dreier. Mit einer passenden Gruppe verliert sie 43 bzw. 80. Keine allgemeine Empfehlung, keine Aktivierung.

## IZ.1 und IZ.2 · Unabhängige Quellen

Die [IS-Kalibrierung](PT11IS_PLAN.md) bleibt eingefroren. 64 neue Starts von 26648 bis 26711 mit je vier Tätigkeiten, neun Eingängen und acht Lagen. Für jede Tätigkeit bilden wir aus den 256 von IS nicht verwendeten Eingaben vier disjunkte Lernmengen mit je 64 Beispielen. Das verhindert Überschneidungen mit eigenen und späteren Prüfaufgaben. Passende Geber lernen die Anfangsregel. Die übrigen erhalten je eine unabhängige fremde Regel, außer bei ausdrücklich gemeinsamem Irrtum. Sechs oder zwei eigene Anfangsfragen je Tätigkeit, danach vier Kontakte für die seltene Tätigkeit und zwölf für jede andere. Es sind dieselben Aufgaben in allen Varianten.

Die Tabelle zeigt vollständige Dreier von je 1.536. Gruppen ohne gemeinsame Herkunft und ohne Kopien erhalten exakt die IS-Gewichte, auch mit vier Beiträgen. Keine künstliche Begrenzung auf zwei Quellen.

| Unabhängige Geber | Sechs Anfangsfragen | Zwei Anfangsfragen |
|---|---:|---:|
| Keine | 555 | 413 |
| Einer passend | 801 | 726 |
| Zwei passend | 922 | 884 |
| Vier passend | 970 | 961 |
| Einer von vier fremd | 931 | 913 |
| Zwei von vier fremd | 821 | 779 |
| Alle vier fremd | 486 | 434 |
| Eigenlehre mit einfacher Fortschreibung | 512 | 432 |

IS ohne Geber verwendet weiterhin die gelernte zeitliche Anpassung. Die einfache Eigenlehre projiziert die eigenen Beobachtungen nacheinander. Sind alle vier Beiträge fremd, liegt die neue Regel um 26 unter bzw. zwei über dieser einfachen Kontrolle.

## IZ.3 bis IZ.6 · Kopien, gemeinsame Herkunft und verdeckter Irrtum

Zuerst werden identische Gewichtszeilen einmal gezählt. Bei verschiedenen Zeilen derselben belegten Herkunft summieren wir die nach Betrag normierten Richtungen und behandeln das Ergebnis als eine Stimme. Eine vollständig aufgehobene Richtung entfällt. Das Hauptverfahren lässt eine solche gemeinsame Stimme nur zu, wenn sie auf den bekannten eigenen Beispielen mehr als die Hälfte richtig beantwortet. Fehlende Folgen bleiben ungezählt. Nach der Entscheidung wird der IS-Stand aus den bereits beobachteten binären Folgen neu gebildet. Die Wiederverwendung ist möglich, weil Handlung und Erfolg hier das richtige Bit festlegen. Diese Annahme gilt nicht allgemein.

| Anfangsfragen und Lage | Hauptregel | Nur gruppieren | Nur Kopien entfernen | IS | Eigen | Mittel | Fehlerzählen |
|---|---:|---:|---:|---:|---:|---:|---:|
| 6, passend und fremd | 762 | 762 | 762 | 762 | 512 | 603 | 748 |
| 6, zusätzlich zwei Kopien der fremden Zeile | 762 | 762 | 762 | 551 | 512 | 402 | 691 |
| 6, drei verwandte fremde Zeilen | 768 | 767 | 584 | 584 | 512 | 396 | 643 |
| 6, dieselben ohne Herkunft | 584 | 584 | 584 | 584 | 512 | 396 | 643 |
| 6, drei verwandte passende Zeilen | 927 | 940 | 970 | 970 | 512 | 806 | 933 |
| 2, passend und fremd | 689 | 689 | 689 | 689 | 432 | 578 | 704 |
| 2, zusätzlich zwei Kopien der fremden Zeile | 689 | 689 | 689 | 501 | 432 | 395 | 654 |
| 2, drei verwandte fremde Zeilen | 693 | 686 | 534 | 534 | 432 | 383 | 644 |
| 2, dieselben ohne Herkunft | 534 | 534 | 534 | 534 | 432 | 383 | 644 |
| 2, drei verwandte passende Zeilen | 881 | 932 | 961 | 961 | 432 | 804 | 901 |

Bei den drei verwandten Zeilen gibt es jeweils einen weiteren passenden Geber. Der Versuch stellt die gemeinsame Herkunft bereit. Er entdeckt und authentifiziert sie nicht. Wenn sie verdeckt bleibt, zeigt sich gegenüber IS keinerlei Schutz. Die Beigabe der Herkunft ändert bei der falschen Gruppe 1.315 bzw. 1.306 von je 7.680 Einzelentscheidungen einschließlich früherer Aufgaben und Teilen der Dreier.

Mit Kopien gewinnt das Hauptverfahren 51 Starts gegen IS und verliert sieben bzw. sechs. Gegen Fehlerzählen sind es 36 zu 18 und 30 zu 20. Die beiden reinen Zusammenfassungen sind hier exakt gleichwertig. Bei falscher Gruppe gewinnt es gegen IS 49 zu zehn und 48 zu neun. Gegen reines Gruppieren bleibt bei sechs Fragen ein Plus von einem Dreier bei 13 zu 13 Starts. Das vorab geforderte Übergewicht der Starts fehlt. Bei zwei Fragen gewinnt es sieben Dreier bei zwölf zu acht Starts und besteht alle dortigen Vergleiche.

## IZ.7 · Grenzen knapper Eigenlehre

Die Regel verwirft 134 bzw. 139 von 256 falschen gemeinsamen Stimmen, aber auch sechs bzw. 20 passende. Mit zwei Fragen kosten diese Fehlentscheidungen gegenüber reinem Gruppieren 51 Dreier. Das Gruppieren selbst kostet in dieser Lage bereits 29 gegenüber IS. Bei sechs Fragen betragen die einzelnen Verluste 13 und 30. Der Zugewinn bei fremder Herkunft rechtfertigt keine pauschale Dämpfung.

| Falsche Gruppe | Einzelne von 1.536 | Seltene von 384 | Frühere von 1.536 | Dreier bei fehlenden Folgen von 192 |
|---|---:|---:|---:|---:|
| Hauptregel, sechs Fragen | 1.219 | 295 | 1.201 | 71 |
| IS, sechs Fragen | 1.094 | 269 | 1.074 | 71 |
| Hauptregel, zwei Fragen | 1.185 | 291 | 1.144 | 72 |
| IS, zwei Fragen | 1.065 | 266 | 1.040 | 62 |

Die acht Starts mit fehlenden Folgen enthalten jeweils zehn ausbleibende Rückmeldungen unter 40 Kontakten. Dort wechseln auch Regeln. Der Unterschied zu den übrigen Starts isoliert den Effekt fehlender Rückmeldungen daher nicht.

**Nächste Hypothese.** Bei gesicherter gemeinsamer Herkunft zunächst eine Stimme verwenden. Die Stärke für voneinander verschiedene Zeilen anschließend mit wachsender eigener Bestätigung schrittweise erhöhen. Exakte Kopien dürfen dabei kein zusätzliches Gewicht erhalten. Auf frischen Starts gegen die feste Gruppenstimme und IS prüfen, wie viel der Verluste bei passenden Gruppen zurückgewonnen wird und wie viel Schutz vor gemeinsamem Irrtum verloren geht. Eine neue Kalibrierung benötigt eigene Lern- und Prüfgruppen.

## IZ.8 bis IZ.10 · Entzug und Nachweis

Im Kopienfall und bei der bekannten falschen Gruppe erhält nur Wartung vier weitere Anwendungen. Danach entfernen wir die vier Quellen einzeln in der Reihenfolge 1, 3, 0, 2. Alle 1.024 Zwischenstände entsprechen dem separaten Neuaufbau. Nach dem letzten Entzug entspricht die Zeile demselben IS-Lerner ohne Geber. Betrieb, Diagnose und Einsatz behalten ihre Zeilen und Antworten. Der Messlauf vertauscht für Wartung zusätzlich die Eingangsreihenfolge und benennt die Geber sowie die gemeinsame Herkunft um. Keine abweichende Zeile. Die Tests verwerfen widersprüchliche Herkunftsangaben für dieselbe Zeile. Eine falsch angegebene, in sich widerspruchsfreie Herkunft bleibt ein offenes Risiko.

Alle 11.776 gepackten Köpfe erzeugen nach isoliertem Neustart ohne Geber und Lerner dieselben Antworten. Der unabhängige Nachrechner rekonstruiert aus den Starts, der unveränderten IS-Kalibrierung und den früheren Referenzrechnern die Lernmengen, Entscheidungen, Rückmeldungen, Gewichte, Entzüge und Antwortmasken. Drei einzeln veränderte Belege scheiterten. Im ersten Entwicklungstest war die persönliche Ausgangssumme am falschen Objekt abgefragt worden. Sie wird jetzt aus den eigenen Anfangsbeobachtungen berechnet. Der korrigierte Test auf dem alten IS-Start 26520 bestand in allen 24 Bedingungen vor der Hauptmessung.

Python 3.12.16 und NumPy 2.3.5. Zehn Tests in 3,139 s, optimiert in 3,003 s, ohne Warnungen oder Auslassungen. Hauptlauf 46,395 s. Optimierte Wiederholung bei anderem Hash-Start in 43,202 s bytegleich, 552.008 Bytes. Unabhängige Nachrechnung regulär und optimiert bestanden. Keine Evidenz für freie menschliche Sprache.

```bash
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1
d=docs/evidence/pt11/source11is
python -B -W error -m unittest test_crowd11iz
python -B -W error scripts/crowd11iz.py | cmp - "$d/iz.json"
python -B -I -S -W error "$d/verify_iz.py"
```
