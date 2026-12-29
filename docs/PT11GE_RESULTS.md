# PT11GE · Einzelne fremde Gewichte nach eigener Rückmeldung

[Vorabplan](PT11GE_PLAN.md) · [Empfänger](../src/vibeweights/transfer11ge.py) · [Messung](../scripts/transfer11ge.py) · [Rohdaten](evidence/pt11/choice11gc/transfer11ge.json) · [Nachrechnung](evidence/pt11/choice11gc/verify_ge.py)

**In keiner der acht Bedingungen gewinnt der Filter gegen den eigenen weitergelernten Stand.** Bei 48 Lehrkontakten und kleiner Lieferung ändert er in beiden Welten keine einzige Frage. Bei größerer Lieferung verliert er vier beziehungsweise zehn Anwendungen. Die vollständige Aufnahme schadet deutlich mehr. Bei drei abweichenden Tätigkeiten, 16 Byte und 48 Lehrkontakten erreicht die selektive Aufnahme 1.098 Treffer. Das sind 203 mehr als bei ungefilterter Übernahme, aber zehn weniger als beim lokalen Lernen. Keine Aktivierung.

| Abweichungen je Quelle | Byte | Lehrkontakte | GD-Tabelle | GD-Stimme | Voll | Zufall | Vertauscht | Selektiv | Neu / verloren | Starts besser / schlechter |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 8 | 32 | 945 | 1.075 | 1.048 | 1.037 | 1.062 | 1.067 | 22 / 30 | 1 / 3 |
| 1 | 8 | 48 | 1.000 | 1.108 | 1.061 | 1.078 | 1.107 | 1.108 | 0 / 0 | 0 / 0 |
| 1 | 16 | 32 | 945 | 1.075 | 1.005 | 1.020 | 1.030 | 1.049 | 32 / 58 | 1 / 6 |
| 1 | 16 | 48 | 1.000 | 1.108 | 1.027 | 1.057 | 1.104 | 1.104 | 12 / 16 | 1 / 1 |
| 3 | 8 | 32 | 945 | 1.075 | 986 | 1.032 | 1.061 | 1.065 | 27 / 37 | 1 / 4 |
| 3 | 8 | 48 | 1.000 | 1.108 | 993 | 1.081 | 1.099 | 1.108 | 0 / 0 | 0 / 0 |
| 3 | 16 | 32 | 945 | 1.075 | 904 | 1.017 | 1.059 | 1.041 | 40 / 74 | 1 / 8 |
| 3 | 16 | 48 | 1.000 | 1.108 | 895 | 1.052 | 1.109 | 1.098 | 15 / 25 | 1 / 2 |

Je Zeile 32 gepaarte Starts, 512 Prüfentscheidungen mit zwei Kontakten, 2.560 Anwendungen, 1.559 mögliche Treffer und keine falsche Zusage. Die letzten beiden Spalten beziehen sich auf die GD-Stimme. Dieselben Anwendungsfälle wiederholen sich über alle Bedingungen. Sie sind keine unabhängigen Stichproben. Jeder Empfänger kennt vor der Bestellung alle vier Tätigkeiten. Eine echte Lücke bleibt als eigene Frage offen.

## Welche Gewichte ändern sich?

Der Projektinitiator gibt das Ziel abnehmbarer Kompetenzen vor. ChatGPT und die beteiligten Agenten entwarfen diese synthetischen Umgebungen, Auswahlregeln und Kontrollen. Die Lernenden schätzen Gewichte aus den späteren Folgen tatsächlich gekaufter Fragen. Weder die Sprache noch die Auswahlregel selbst entstehen dabei aus freiem Lernen.

Die [GD-Stimme](PT11GD_RESULTS.md) erreichte in den früheren Endprüfungen 1.898 Treffer. Sie war damit vor Beginn der GE-Messung die lokale Basis. Für ein Tätigkeitswort im unbekannten Paar zählt ein nichtleerer Ertrag als Stimme. Drei Anwendungen sprechen für die bezahlte Frage, eine für die andere. Der vorzeichenbehaftete Mittelwert mal 1,5 schätzt den Ertragsunterschied. Bei null wird die Prüfung gewählt. Alle acht GD-Vergleiche laufen mit. Bei 32 Kontakten erreicht die GD-Regression auf den neuen Starts sogar 1.077 Treffer, bei 48 Kontakten 1.091. Die vorab festgelegte Basis bleibt dieselbe.

Die beiden Quellen sind pro Start getrennt unterrichtet und tragen neue, dem Empfänger unbekannte Vorzugsfragen. Ihre Abweichungen werden unabhängig gezogen, die Kenntnis derselben Tätigkeit kann sich also auf beiden Seiten überlappen. Beide lernen je 32 Fragen mit 64 Kontakten. Der Empfänger investiert 16 eigene Kontakte vor Bestellung und je 16 in zwei weiteren Blöcken. Die Sender übergeben nach dem Vorunterricht je zwei oder vier vorzeichenbehaftete FT-Summen ohne Vorschau. Jedes Gewicht kostet zwei Nutzbytes für Wortindex und um 24 verschobenen Wert. Bestätigung und Empfängerstand zählen separat vom übertragenen Inhalt. Rechnerzeit wird hier nicht bepreist. Auch lokale Kontrollen tragen den Preis der ungenutzten Lieferung. Ohne Beschaffung sind sie entsprechend günstiger.

Bei acht bezahlten Beobachtungen pro Tätigkeit und gleichverteilter Wahl schätzt ein Viertel der Summe den Ertragsunterschied. In der gemeinsamen Rechnung erhält jede Quelle die Hälfte dieses Schätzers. Die lokale Basis wird weiterhin vollständig aktualisiert. Der Filter halbiert den fremden Beitrag bei ausgeglichener späterer Evidenz, verwendet ihn bei überwiegender Zustimmung voll und entfernt ihn bei Widerspruch dauerhaft. Das geschieht nach jedem Block. Im Zufallsvergleich werden dieselben Stärken über alle gelieferten Einzelgewichte neu verteilt. Die Vertauschung kehrt die Tätigkeitsreihenfolge innerhalb jeder Quelle vor der Bewertung um.

Über die vier Kombinationen aus Nutzlast und Quellenkonflikt gibt es 768 Einträge. Von der ersten zur zweiten Prüfung steigen 47 Beiträge von halber auf volle Stärke. Sechs sinken auf halbe Stärke. 56 weitere entfallen. Gegen die eigene Stimme ändert die Auswahl in Tabellenreihenfolge 16, 0, 28, 8, 20, 0, 36 und 12 Fragen. Eine Änderung der Zahl allein belegt keine veränderte Anwendung.

Ein weiterer eigener Block nach der Prüfung erhöht den lokalen Unterricht auf 64 Kontakte. Der Empfänger speichert und liest seinen neuen Stand. 419 Beiträge sind dann bereits automatisch entzogen. Aus separaten Kopien werden die übrigen 349 einzeln entfernt, 188 davon bei noch aktivem zweitem Beitrag derselben Tätigkeit. Für alle 768 Fälle wird der Verlauf ohne den jeweiligen Eintrag nachgebaut. Lokale Gewichte, alle aktiven Einträge, der gefaltete Kopf und die übrigen Sperrvermerke stimmen exakt überein. Die Kennung der Geschichte und der neue Sperrvermerk unterscheiden die beiden Wege absichtlich. Das Verfahren setzt einen vertrauenswürdigen Host für Herkunft und Revisionen voraus. Es verhindert kein gemeinsames Zurücksetzen des Empfängers und seiner außerhalb gehaltenen Bestätigung.

## Folgeversuch mit einer vollständig unbekannten Tätigkeit

[Eigener Vorabplan](PT11GE_BRIDGE_PLAN.md) · [Regel](../src/vibeweights/bridge11ge.py) · [Messung](../scripts/bridge11ge.py) · [Einzelbelege](evidence/pt11/choice11gc/bridge11ge.json) · [Nachrechnung](evidence/pt11/choice11gc/verify_bridge11ge.py)

**Eine echte Lücke ändert das Ergebnis.** Bei über Tätigkeiten hinweg zusammenhängender Übereinstimmung gewinnt die Auswahl 133 Treffer gegen die lokale Stimme. Die einfache Wahl nach bisheriger Übereinstimmung gewinnt 169. Gezieltes eigenes Lernen gewinnt 1.036 in der Lücke, kostet aber 145 Treffer auf bekannten Tätigkeiten. Der Filter verfehlt das vorab festgelegte Ziel. Der Vorteil fremder Beiträge hängt in diesem Versuch von der verborgenen Struktur der Quellen ab.

| Verfahren | Lücke bei gemeinsamer Tendenz | Lücke bei unabhängiger Tendenz | Bekannte Tätigkeiten in beiden Welten |
|---|---:|---:|---:|
| GD-Wortkopf | 3.018 | 3.018 | 10.377 |
| GD-Tabelle | 3.017 | 3.017 | 11.792 |
| GD-Regression mit allen Merkmalen | 3.017 | 3.017 | 12.542 |
| GD-Stimme | 3.017 | 3.017 | 12.558 |
| Beide fremden Gewichte vollständig | 3.064 | 3.084 | 12.558 |
| Vertauschte Zuordnung | 3.090 | 3.044 | 12.558 |
| Nur bestätigte Übereinstimmung | 3.114 | 2.990 | 12.558 |
| Einfacher Vorsprung | 3.186 | 3.035 | 12.558 |
| Selektiv mit Umkehr | 3.150 | 2.965 | 12.558 |
| Vier eigene Fragen zur Lücke | 4.053 | 4.053 | 12.413 |

Die vier übrigen GD-Verfahren erreichen in der Lücke ebenfalls jeweils 3.017. Für die 512 neuen Starts gibt es pro Welt und Verfahren 2.048 Prüfentscheidungen mit 10.240 späteren Anwendungen zur Lücke und dreimal so viele zu den bekannten Tätigkeiten. Davon sind 6.110 beziehungsweise 18.603 gültige Zusagen möglich. Keine falsche Zusage. Jede der 14 Alternativen trägt je Start 128 fremde und 36 eigene Lehrkontakte, 16 Nutzbytes und 32 Prüfkontakte. Vor der Bestellung gibt es sechs eigene Fragen zu den drei bekannten Tätigkeiten, danach zwölf. Die Zielkontrolle verschiebt die letzten vier eigenen Fragen zur Lücke. Die anderen 14 bleiben unverändert.

### Wie aussagekräftig sind die anderen Tätigkeiten?

Je Quelle gilt verdeckt eine gemeinsame Wahrscheinlichkeit von 80 oder 20 Prozent, dass ihre Vorzugsfrage zur Empfängerwelt passt. In der Nullkontrolle wird dies pro Tätigkeit unabhängig mit 50 Prozent gezogen. Im Mittel ist keine Quelle vorab bevorzugt. Von je 4.096 Vergleichen der tatsächlichen Vorzugsfragen stimmen 2.028 beziehungsweise 2.027 überein. Die Differenz liegt in der Verteilung innerhalb der Quellen. Alle vier oder keine Tätigkeit stimmen bei 416 der 1.024 Quellen im ersten Versuch überein, in der Nullkontrolle nur bei 108. Die Vorzugsfragen selbst bleiben der Auswahl verborgen.

- Für jede bekannte Tätigkeit bilden die vier späteren eigenen Folgen ein Urteil ab zwei Netto-Stimmen. Das fremde Gewicht muss ein Vorzeichen tragen. Zwei oder drei bestätigende Urteile ohne Gegenstimme lassen den fremden Beitrag zur Lücke zu. Ausschließlich widersprechende Urteile in derselben Anzahl kehren dessen Vorzeichen um. Die einfache Wahl nimmt den höchsten positiven Vorsprung zustimmender Urteile, bei Gleichstand die Summe. Die lokale Stimme in der Lücke ist null. Ein eigener oder gemeinsamer Gleichstand wählt die Prüfung.
- In der Welt mit gemeinsamer Tendenz sind 180 Beiträge bestätigt und 191 gegenläufig. Bei 226 Starts greift keine Quelle, bei 201 eine und bei 85 beide. Die resultierende Summe ist 238-mal null, 142-mal positiv und 132-mal negativ. Nur die 132 negativen Summen ändern die Frage. Bei unabhängigen Quellen sind es 108. Einzeln entfernt hinterlässt jede Quelle die unveränderte Bewertung der anderen. Der Empfänger stellt die bekannten Fragen in beiden Fällen genau wie die GD-Stimme.
- Beispiel aus Start 14043 mit gemeinsamer Tendenz. Die Lücke ist „diagnose“. Quelle A hat für die Lücke +6 und zwei Gegenstimmen ohne Zustimmung, B hat +4 und zwei Zustimmungen. Die Summe nach Umkehr ist −2. Die Freigabe gewinnt neun richtige Anwendungen, vier bisher richtige entfallen. Dieser Einzelfall belegt keine allgemeine Überlegenheit der Umkehr.

### Gewinne und Verluste

Gegen die lokale GD-Stimme gewinnt die selektive Regel bei gemeinsamer Tendenz 843 Anwendungen und verliert 710. Sie gewinnt 77 Starts und verliert 49, mit Abständen von −11 bis +10 und einer Stichprobenstandardabweichung von 2,83 Treffern je Start. Gegen die einfache Auswahl reichen 74 Siege bei 67 Niederlagen für insgesamt 36 Treffer weniger. Bei unabhängiger Tendenz gewinnt die Regel gegen die lokale Stimme 609 Anwendungen und verliert 661, mit 45 gewonnenen und 54 verlorenen Starts. Die Differenz der Gewinne zwischen den gepaarten Welten beträgt +185, mit 75 positiven und 38 negativen Paaren, Abstand −11 bis +11 und Standardabweichung 2,56. Die Zahlen beschreiben diese Stichprobe.

Die vier eigenen Fragen zur Lücke gewinnen gegen die lokale Stimme 1.972 und verlieren 936 richtige Anwendungen in der Lücke. Auf den übrigen Tätigkeiten entstehen 282 neue und 427 verlorene Treffer. Der Gesamtsaldo ist +891. Das spricht dafür, gezielte eigene Beobachtungen und die Kosten verdrängter bekannter Anwendungen gemeinsam zu bewerten. Der nächste Nachweis sollte klären, wann eine eigene Frage zugänglich ist und wann fremde Erfahrung bei nachgewiesener gemeinsamer Zuständigkeit ihren Preis rechtfertigt. Der Versuch simuliert beide Quellen, ein überschaubares Vokabular und dieselbe Grammatik. Er belegt keine Übertragung auf freie Sprache, reale Populationen oder beliebige Modelle.

## Nachbau und Gegenproben

[Verträge und Eingangstests](../tests/test_transfer11ge.py) · [Unabhängige Empfängerprüfung](../tests/test_guard11ge.py) · [Gegenproben für die Lücke](../tests/test_guard_bridge11ge.py) · [GD-Nachrechnung](evidence/pt11/choice11gc/verify_gd.py)

Die Anwendung verwendet die gespeicherten [GD-Gewichte](evidence/pt11/choice11gc/model11gd.json) und den fest gebundenen [GD-Endstand](evidence/pt11/choice11gc/local11gd.json). Vor der Freigabe der Prüfungen treffen isolierte Prozesse ausschließlich aus den gefalteten Köpfen und sichtbaren Hinweisen die Wahl. Ein zweiter Prozess erhält nur die selektiven Köpfe. Die FH-Arbeitskopie führt danach die bezahlte Frage und die fünf späteren Anwendungen aus. Die alten FH-Antworten blieben unverändert. Die Nachrechnung verwendet nur die Standardbibliothek und erstellt auch die GD-Referenz neu.

In beiden Berichten nennt `arms` die Reihenfolge. In `choices` steht je Verfahren eine Hexziffer, deren Bits 0 bis 3 die Freigabe statt der Prüfung für „wartung“, „betrieb“, „diagnose“, „einsatz“ kennzeichnen. Dieses Muster wiederholt sich viermal. Die 80 Bits in jeder Anwendungsmaske sind von rechts ab null nummeriert. Stelle `5*j+k` bezeichnet Prüfentscheidung j und Anwendung k in FT-Reihenfolge. Erst die Aussagen zur Prüfung, dann zur Freigabe, zuletzt die mehrdeutige Kurzform. Die häufigere Aussage belegt drei Stellen. `possible` enthält alle gültigen Anwendungen, `hits` je Arm die tatsächlichen Treffer. `gained` und `dropped` geben die beiden exakten Mengendifferenzen des selektiven Kopfs gegenüber der lokalen Stimme an. `diffs` enthält Saldo, gewonnene und verlorene Starts, Minimum und Maximum. Im Folgeversuch kommt die Summe der quadrierten Startdifferenzen hinzu. Dort enthält `evidence` je Quelle Zustimmung und Widerspruch, `weights` die fünf Summen der Übernahmeverfahren in Armreihenfolge.

- Vor der Hauptmessung ließen sich unerreichbare Ertragssummen von ±23 und unvereinbare Stimmen für Beiträge derselben Tätigkeit einlesen. Fünf Teilfälle reproduzierten den Fehler. Der Empfänger prüft jetzt die erreichbaren Summen aus acht Antworten sowie die gemeinsame Evidenz. Der Versuch verwendet zwei Quellen. Weitere bestätigte Revisionen lassen sich getrennt entziehen. Die Skalierung ist nur für zwei Quellen untersucht.
- Der erste Stand verwendete Start und Konfliktlage in der Empfängerkennung. Die Rechenregel nutzte beide Angaben nicht. Eine Gegenprobe am Eintritt zeigte trotzdem, dass der Empfänger sie lesen konnte. Beide Versuche verwenden nun unabhängige zufällige Kennungen ohne diese Angaben. Bei umsortierten Zeilen konnte der Folgeversuch unterschiedliche Starts zur Streuungsberechnung paaren. Die ursprüngliche Reihenfolge war korrekt. Jetzt müssen Startmengen, Lücke und lokale Referenz übereinstimmen, jeder Start muss je Welt genau einmal vorkommen.
- Ein Test mit gleich vielen richtigen Zusagen auf vollständig verschiedenen Positionen weist 25 Gewinne und 25 Verluste aus. Weitere Gegenproben prüfen 1.372 Stimmkombinationen, Entzug, falsche Revisionen und real bezahlte Kontakte vor und nach dem Neustart.

```sh
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python -B -W error -m unittest test_guard11ge test_transfer11ge test_guard_bridge11ge test_meaning11ft test_filter11ga test_guard11fz test_partial11fz
set -o pipefail
PYTHONHASHSEED=122 python -B -W error scripts/transfer11ge.py | cmp docs/evidence/pt11/choice11gc/transfer11ge.json -
PYTHONHASHSEED=123 python -B -W error scripts/bridge11ge.py | cmp docs/evidence/pt11/choice11gc/bridge11ge.json -
python -I -B -W error docs/evidence/pt11/choice11gc/verify_ge.py
python -I -O -B -W error docs/evidence/pt11/choice11gc/verify_ge.py
python -I -B -W error docs/evidence/pt11/choice11gc/verify_bridge11ge.py
python -I -O -B -W error docs/evidence/pt11/choice11gc/verify_bridge11ge.py
```

Unter Python 3.12.16 mit NumPy 2.3.5 bestanden 38 Tests in 7,733 s ohne Überspringen, Warnung oder Abbruch. Die ersten vollständigen Messungen benötigten 22,855 s und 125,549 s. Ein zu früh gestarteter Vergleich des Folgeversuchs las die noch leere Referenzdatei. Nach 132,412 s endete dieser Versuch bei der Ausgabe mit `BrokenPipeError` und lieferte keinen Vergleich. Nach abgeschlossenem Referenzlauf erzeugten beide vollständigen Skripte mit den neutralen Kennungen in 24,786 s und 166,350 s bytegleiche Berichte. Beide Nachrechnungen bestätigten normal und mit `-O` die 49.152 und 229.376 Prüfentscheidungen. Mit je einmal rekonstruierter Referenz verwarfen sie jeweils 16 einzeln beschädigte Berichtskopien trotz neu gesetzter Prüfsumme. Die Prüfungen betreffen Arbeitskopien. Weltbildkern und aktive Population wurden nicht beschrieben.
