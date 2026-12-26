# PT11BY · Zehn geänderte Zeilen oder alle mit vier Bit?

[Vorabplan](PT11BY_PLAN.md) · [Paket und Auswahl](../src/vibeweights/carve11by.py) · [Versuch](../scripts/carve11by.py) · [Tests](../tests/test_carve11by.py) · [Messdaten](evidence/pt11/carve11by/carve.json)

**Die einfache INT4-Änderung ist hier die bessere Kompression.** Die zehn ausgewählten Zeilen bewahren 39,8 % und 25,6 % des vollständigen Nettogewinns auf Stimme A. Das Ziel von 80 % scheitert in beiden Reihen. Die sechs Byte kleinere dichte Änderung bewahrt 99,2 % und 97,6 %. Bei gleichem Zeilenbudget verbessert eine lineare Rekonstruktion den Nutzen erheblich. Auch sie erreicht die einfache Quantisierung in keiner Reihe.

## Vergleich vor der Aufnahmeentscheidung

Je Reihe 20 BW-Aufteilungen, 4.000 Wertungen auf A und 14.000 auf den anderen Stimmen nach dem Lernen von B. Die Tabelle zeigt den **erzwungenen** Wechsel gegenüber A1+C+B. Ausgangspunkt sind 3.464 bzw. 3.496 richtige A-Antworten. Das Update umfasst den vollständigen neuen Ausgangsbias. Alle Varianten behalten das ursprüngliche Gate und dieselbe Distanzprüfung, neu an die entstandenen Gewichte gebunden.

| Eingriff | Update in Byte | Netto A ab 27780 | Netto A ab 77780 | Bruttoverluste außerhalb A je Reihe |
|---|---:|---:|---:|---:|
| A1 beibehalten | 0 | 0 | 0 | 0 / 0 |
| 10 Zeilen, 16 A-Spuren | 519 | +53 | +21 | 0 / 0 |
| 20 Zeilen | 929 | +63 | +39 | 0 / 0 |
| 40 Zeilen | 1.749 | +92 | +61 | 0 / 0 |
| 10 Zeilen, eine A-Spur | 519 | +48 | +18 | 0 / 0 |
| 10 Zeilen, 16 alte Spuren | 519 | +48 | +20 | 0 / 0 |
| Nur Aktivierung | 519 | +15 | +10 | 1 / 0 |
| Nur Änderungsstärke | 519 | +52 | +21 | 0 / 0 |
| Zufall 0 bis 3 | 519 | +25, +24, +23, +34 | +12, +11, +8, +6 | 0–1 / 0 |
| Rekonstruktion aus alter Reserve | 519 | +122 | +61 | 0 / 0 |
| Rekonstruktion aus A2-Übungen | 519 | +129 | +72 | 0 / 0 |
| INT4-Änderung aller Zeilen | 513 | +132 | +80 | 1 / 0 |
| Vollständiger Ausgang | 3.309 | +133 | +82 | 1 / 0 |
| Lokal auf 160 Paaren weiterlernen | 0 bei vorhandenen Paaren | +133 | +82 | 1 / 0 |

Die zehn Zeilen gewinnen auf A 55 bzw. 26 Antworten und verlieren 2 bzw. 5. Die Nebenverlustgrenze von fünf ist eingehalten. Auch 40 Zeilen unterschreiten das Gewinnziel. Ein **spezifischer Vorteil der Spuren** ist nach der vorab festgelegten Regel nicht nachgewiesen. In der zweiten Reihe liegt die reine Änderungsstärke gleichauf. Mit nur einer Spur bleibt der Effekt ähnlich. Die Ausgleichsrechnung auf 160 Übungen überschreitet die Gewinnschwelle, verwendet dafür mehr Beobachtungen als die direkte Auswahl und zusätzliche Rechenarbeit. Sie ist eine eigene Kontrollvariante.

## Was BX tatsächlich aktiviert

Jedes der drei Angebote erhält pro Linie ein eigenes Journal mit identischem A1 und C. Der Empfänger verwendet 60 lokale beschriftete A-Töne und schützt 250 alte sowie 60 separate C-Töne. A1 muss mindestens zwei Treffer gegenüber Abschalten bringen und das Angebot mindestens zwei weitere. Jede geänderte Reserveantwort sperrt die Aufnahme. B wird danach gelernt. Die folgenden Resultate enthalten auch alle Ablehnungen.

| Angebot | Annahmen von 20 ab 27780 / 77780 | A gewonnen und verloren ab 27780 | A gewonnen und verloren ab 77780 | Netto A |
|---|---:|---:|---:|---:|
| Zehn Zeilen | 1 / 2 | 4 / 0 | 2 / 0 | +4 / +2 |
| INT4 | 6 / 6 | 73 / 10 | 58 / 16 | +63 / +42 |
| Vollständig | 5 / 6 | 47 / 8 | 58 / 14 | +39 / +44 |

Keiner dieser drei geprüften Wege verliert Treffer außerhalb A. A1 gilt auf 18 bzw. 16 Linien als nützlich. Nur bei Linie 27795 unterscheidet sich die Annahme von INT4 und vollem Ausgang. Ausgehend von 50 eigenen Treffern erreicht INT4 53 und der vollständige Ausgang 51. Der Empfänger akzeptiert nur INT4. Auf den Endfällen dieser Linie würde der volle Ausgang +24 und INT4 +22 erreichen. Der größere Gesamtnutzen nach Annahme in der ersten Reihe lässt sich daher nicht als allgemeiner Qualitätsvorteil der Rundung lesen.

Alle 26 angenommenen Angebote ließen sich nach Aufnahme von B aus dem wieder geöffneten Journal zurücknehmen. Das Ergebnis entsprach bytegenau dem unabhängigen Aufbau A1+C+B. In BY wird die Datei im selben Prozess neu geöffnet. Der isolierte Neustart wird in BX geprüft.

## Was gelernt, übertragen und vorausgesetzt wurde

- Die [BW-Reihen](PT11BW_RESULTS.md) liefern A1 aus 40 und A2 aus weiteren 160 beschrifteten Übungen derselben Stimme. Das Gate sieht bereits die 200 Trainingsaufnahmen. Die Indizes 20, 23, 26 und 29 je Ziffer dienen der Distanzkalibrierung, die übrigen sechs zwischen 20 und 29 der lokalen Kontrolle. Die Endblöcke sind davon getrennt. Das lokale Weiterlernen aus deserialisiertem A1 reproduziert in 40 von 40 Linien A2 inklusive der gebundenen Prüfung.
- Die Auswahlregel ist von außen vorgegeben. Für jede Zeile wird die Änderung über die zehn Klassen zentriert und ihre quadrierte Länge mit der mittleren quadrierten Aktivierung multipliziert. Ein separater Zufallsstrom pro Linie zieht 16 der 160 Übungen ohne Labels. Die erste davon dient der Einzelspur. Die 16 alten Spuren kommen aus der permutierten Reserve. Vier getrennte Zufallsströme liefern die Kontrollmasken. Gleichstände entscheidet die ursprüngliche Zeilennummer.
- Die Rekonstruktion verwendet dieselben zehn Dimensionen. Kleinste Quadrate passen deren Gewichtsänderungen an die zentrierte Änderung der vollständigen Ausgangswerte auf 250 alten bzw. 160 A2-Eingaben an. Der Bias wird separat übernommen. Die dichte Referenz codiert die 800 unzentrierten Differenzen mit einer gemeinsamen FP32-Skala und Werten von −7 bis +7.
- Das Update enthält 69 Byte für Format, Variante, Bindung an die alte Einzelrevision einschließlich ihrer Prüfung und Prüfsumme, dazu 40 Byte Bias. Pro ausgewählter Zeile folgen ein Indexbyte und 40 Gewichtsbytes. INT4 braucht stattdessen 400 Byte plus vier Byte Skala. Der volle Ausgang benötigt keine Indizes. Falsche Ausgangsfassung, fremde Prüfentscheidung, beschädigte Nutzdaten und ungültige Zeilennummern werden abgewiesen. Die Prüfsummen authentifizieren keinen Absender.
- Die 519 bzw. 513 Byte sind ausschließlich die übertragene Änderung. Der Empfänger besitzt bereits A1+C samt Prüfungen mit 41.170 Byte. Darin enthalten sind die gemeinsame Basis und die vorhandenen Zugänge. Als separates Einzelmodell belegt A1 28.316 Byte und seine Prüfung weitere 3.821 Byte. Der Empfänger baut aus dem Update eine reguläre 5.232-Byte-Kapsel und eine neu gebundene Prüfung. Alle ausführbaren Endverbünde benötigen 50.159 Byte. Für die lokale Wiederholung müssen die 160 beschrifteten Paare bereits vorliegen. Ihre FP64-Tonmerkmale allein belegen 614.400 Byte. Für die Übernahmeprüfung kommen lokal 370 Töne mit zusammen 1.420.800 Byte Merkmalen hinzu. Die Zahlen sind keine Messung des Spitzenbedarfs oder der Datenbankgröße.

## Prüfung und Grenzen

Mit den [AY-Daten](COURSE11BP.md) in einem frischen Ausgabepfad ausführen.

```sh
export PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
unset OPENBLAS_CORETYPE NPY_DISABLE_CPU_FEATURES
python -m unittest discover -s tests -p test_carve11by.py
python scripts/carve11by.py --data data --out tmp/by/carve.json
```

Die JSON-Zähler unter `stats` und `totals` folgen der Ordnung alte Stimmen, A, C, B. Jede Gruppe enthält richtig, gewonnen, verloren gegenüber Behalten. Die Einträge mit Präfix `bx_` enthalten die reale Auswahl. Für alle 40 Linien wurden der volle Endhash und die Trefferzahlen gegen die gespeicherten [BW-Daten](evidence/pt11/team11bw/team.json) kontrolliert. Für Behalten, zehn Zeilen, INT4 und vollen Ausgang stimmten die BX-Ausgaben und Besitzer mit BW überein. Das Nullsetzen aller Endaufnahmen der angenommenen Linie 27793 veränderte nur die Endzählungen. Die sechs wiederverwendeten Stimmen begrenzen die Aussage. Eine Auswahl interner Komponenten eines Sprachmodells oder ein Nutzen auf fremden Personen ist damit nicht belegt.

Python 3.12.16 und NumPy 2.3.5. Sieben Tests bestanden in 0,509 s ohne Warnungen, Auslassungen oder Abbrüche. Der Hauptlauf dauerte 57,782 s, die Wiederholung mit `PYTHONHASHSEED=819` einschließlich Start und Vergleich 54,284 s. Beide lieferten dieselben 62.217 Byte mit SHA-256 `9eb5e14d5f74f0f9e03d6341932ebb040fa09724544f31b5a48cf05b47c70966`.
