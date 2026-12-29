# PT11FO · Lohnt sich die bezahlte Prüfung eines Startankers?

[Vorabplan 35b1ccdc](PT11FO_PLAN.md) · [EK-Erweiterung](../src/vibeweights/anchor11fo.py) · [Messung](../scripts/anchor11fo.py) · [Tests](../tests/test_anchor11fo.py) · [Rohdaten](evidence/pt11/feedback11fk/anchor11fo.json) · [Gegenrechnung](evidence/pt11/feedback11fk/verify_anchor.py)

**Das Hauptziel ist bei beiden Grenzen verfehlt.** Für denselben Preis vermeidet die gezielte Prüfung alle acht Fehlentscheidungen. Die acht Fälle bleiben offen. Vier neue richtige Zuordnungen kommen hinzu, fünf gehen verloren. Alle 63 Startbeispiele bleiben nach Neustart richtig. Kein allgemeiner Nachweis besserer Wiederverwendung oder besserer Auswahl als bei pauschaler Prüfung.

## Mechanismus und Abgrenzung

Ausgangspunkt ist der lokale FN2-Befund bei atelier und hafen. In je zwei von drei Startsätzen erscheint ein Wort ausschließlich in einem Fachgebiet. EK behandelt es als festen Anker und wählt es bei aktiven Rückfragen nicht mehr aus. Damit fallen sogar fremde Szenen wie „in der verlaengerung faellt das siegtor“ unter Fotografie. Die Projektvorgabe zielt auf erweiterbare, abnehmbare Lernwege. ChatGPT hat die folgenden Auswahlregeln vorgegeben. Die Antworten der simulierten Lehrperson bestimmen die gespeicherten Zuordnungen. Die Auswahlregel selbst wird nicht gelernt.

- Die unveränderte lokale FJ-Fortsetzung ohne Vektoren dient als Referenz. Das Skript prüft ihre gespeicherten Bytes gegen den lokalen Arm und gleicht die vier ersten bezahlten Schritte aller Arme ab. Die EK-Auswahl sieht nur Startbelege, öffentliche Angebote und bisher bezahlte Antworten.
- Der pauschale Arm prüft alle auch im Angebot vorkommenden Startanker, soweit das Budget reicht. Die gezielte Variante bevorzugt eine Konkurrenz zweier gegenwärtig aktiver Fachgebiete in einem Angebot. Als zweites Signal gilt ein Anker in nur einem Teil seiner Fachbeispiele, wenn mindestens zwei Angebote außer diesem Anker kein Wort gemeinsam haben. Bei gleicher Priorität entscheidet die Zahl der betroffenen Angebote, danach die EK-Reihenfolge. Ein Signal ermöglicht eine Frage, entzieht selbst keine Zuordnung.
- Die Prüfung belegt einen regulären Wortkontakt nach den vier gemeinsamen Schritten. Der bestehende EK-Pfad verbucht und verarbeitet die Antwort. Eine Ablehnung oder eine widersprechende Klasse entfernt die aktive Zuordnung. Ein abweichender Lehrwert allein kann das Wort nicht einem anderen Bereich zuschlagen. Die optionale Folgevariante gibt danach normalen Wortfragen den Vorrang, wenn sie mindestens zwei erneut offen gewordene und weiterhin ungeklärte Angebote abdecken.
- Der Unterricht läuft in einem getrennten Prozess ohne Prüfmaterial. Er wiederholt die Ausführung bei umgekehrter Eingabereihenfolge. Der Prüfprozess erhält nur Prüfmaterial und gespeicherte EL-Räte. Er lädt in jeder Gruppe jede unterschiedliche Kopie einmal mit ihrer Prüfsumme, insgesamt zwölf Modelle für 56 Vergleiche. `Council.ask` prüft die Wahl des Fachgebiets. Die Messung belegt keine neuen Rollen oder freie Sprachproduktion. Die Erweiterung ist nur im Unterricht erforderlich. Ein gespeicherter, unveränderter Rat kann weiterhin separat geladen werden. Keine native Abfrage, keine Aktivierung und keine Änderung am EK-Standard.

## Ergebnisse auf sieben Entwicklungsgruppen

Je Arm und Grenze 252 neue Fachszenen, 105 absichtlich offene und 63 alte Szenen. Jede Grenze gilt je Gruppe. Die beiden Grenzen verwenden dieselben Beispiele. Die letzten zwei Spalten zählen gegenüber der unveränderten Fortsetzung. Eine falsche Themenwahl ist eine Antwort im falschen Fachgebiet. Eine Fehlzusage ist eine Antwort auf eine Szene ohne Sollgebiet.

| Grenze und Arm | Richtige neue | Falsches Thema | Offen trotz Soll | Fehlzusagen | Alte richtig | Gewonnen | Verloren |
|---|---:|---:|---:|---:|---:|---:|---:|
| 144 Bit lokal | 82 | 4 | 166 | 4 | 63 | 0 | 0 |
| 144 Bit pauschal | 81 | 0 | 171 | 0 | 63 | 4 | 5 |
| 144 Bit gezielt | 81 | 0 | 171 | 0 | 63 | 4 | 5 |
| 144 Bit mit Folgefragen | 77 | 0 | 175 | 0 | 63 | 4 | 9 |
| 12 Kontakte lokal | 85 | 4 | 163 | 4 | 63 | 0 | 0 |
| 12 Kontakte pauschal | 84 | 0 | 168 | 0 | 63 | 4 | 5 |
| 12 Kontakte gezielt | 84 | 0 | 168 | 0 | 63 | 4 | 5 |
| 12 Kontakte mit Folgefragen | 80 | 0 | 172 | 0 | 63 | 4 | 9 |

Die 144-Bit-Arme verwenden je 996 Bit in 82 Kontakten. Mit zwölf Kontakten je Gruppe sind es 1.022 Bit in 84 Kontakten. Der abgerechnete Ankeranteil beträgt bei allen Prüfvarianten zwei Kontakte mit zusammen 24 Bit, bereits enthalten. Die gespeicherten sieben Modelle belegen zusammen 6.621 gegenüber 6.636 Byte bei gezielter Prüfung unter der Bitgrenze, 6.679 gegenüber 6.694 Byte unter der Kontaktgrenze. Die ausgewiesenen 82 und 84 Kontakte gelten pro Variante. Über vier Varianten sind das 664 Kontakte. Der Gegenprüfer zählte im vollständigen Versuch 1.438 simulierte Lehreraufrufe einschließlich der Wiederholung in umgekehrter Reihenfolge und der 110 zusätzlichen Kontakte für die FJ-Kontrolle.

Die unveränderten Gruppenkosten betreffen den simulierten Lehrkanal. Laufzeit, Speicher im Betrieb und Zeit einer menschlichen Lehrperson sind darin nicht enthalten.

| Gruppe | Lokal bei 144 Bit / 12 Kontakten | Gezielt | Mit Folgefragen |
|---|---:|---:|---:|
| ek | 16 / 16 | 16 / 16 | 16 / 16 |
| next | 11 / 11 | 11 / 11 | 11 / 11 |
| probe | 6 / 7 | 6 / 7 | 6 / 7 |
| fresh | 13 / 13 | 13 / 13 | 13 / 13 |
| markt | 12 / 14 | 12 / 14 | 12 / 14 |
| atelier | 13 / 13 | 11 / 11 | 11 / 11 |
| hafen | 11 / 11 | 12 / 12 | 8 / 8 |

**Wo der Unterschied entsteht.** Nur in atelier und hafen taucht ein Startanker im Angebot auf. Das zweite Signal löst bei beiden den fünften Kontakt aus. Die Lehrperson bezeichnet „das“ und „am“ als mehrdeutig. Die stärkere Konkurrenz zwischen bestätigten Rollen wird nur im künstlichen Test erreicht. Eine pauschale Prüfung zahlt hier für exakt dieselben Anker. Die neun alten Szenen je betroffener Gruppe behalten andere eindeutige Anker.

- In atelier gewinnt die gezielte Prüfung „objektiv“ und „hosenbein“. Drei bisher zufällig durch „das“ gelöste Fotoszenen bleiben offen. Der Kontakt für „blende“ entfällt und kostet einen weiteren Treffer. Zwei falsche Fachwahlen und zwei unzulässige Zusagen verschwinden.
- In hafen lösen die neuen Antworten zur Bezeichnung „frachter“ zwei zusätzliche Aufgaben. Die Szene mit „am stapler“ verliert ihre bisher richtige Zuordnung. Zwei falsche Fachwahlen und zwei unzulässige Zusagen verschwinden auch hier. Die Folgevariante fragt dagegen früh nach „das“ und „wartet“, beide mehrdeutig. Sie gewinnt zwei Szenen über „mast“, verliert insgesamt fünf und bleibt hinter dem regulären Ablauf.
- In markt enthalten zwei neue Sätze „nicht“ beziehungsweise „ohne“. Die bestehende EK-Sperre lässt sie in allen Armen offen. Das gemeinsame Prüfmaterial bleibt unverändert.

## Nachbau und Grenzen

Mit `PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F` als Umgebungsvariablen und `python -B -W error scripts/anchor11fo.py` lief die Messung mit PYTHONHASHSEED 401 und 802 in 6,298 und 5,174 Sekunden. Je 91.026 Byte einschließlich Zeilenumbruch, SHA-256 `288585ef2598a355ed8afe2f759547d6282855e284dacfd48a46a9cd5187d28c`. Der erste kleine Durchlauf auf atelier bestätigte den bezahlten Wechsel und die Rücklesbarkeit vor den Gesamtläufen.

Sieben neue Tests in 2,310 Sekunden, danach 32 Tests in 55,714 Sekunden mit `python -B -W error -m unittest test_experts11el test_guard11ek test_inquiry11ek test_paths11fj test_pivot11fd test_anchor11fo`. Keine Fehler, Auslassungen oder Warnungen. Die Gegenrechnung mit Standardbibliothek rekonstruiert aus den protokollierten Antworten und den Startsätzen Gewichte, Modellbytes, Preise, Auslöser, Zuordnungen, Gewinne und Verluste. Die erste Gegenrechnung verwarf irrtümlich auch Wörter mit mehreren unterschiedlichen Startklassen als Kandidaten einer offenen Wortfrage. Nur bei genau einer Klasse ist die binäre Gegenfrage vorgesehen. Nach Korrektur stimmt die Rechnung und erkennt unter `-O` 14 manipulierte Kopien. Sie setzt die protokollierten Lehrantworten voraus. Die vollständige EK-Rangfolge wird im erneuten Hauptlauf geprüft.

**Verbleibender Einfluss nach einer Ablehnung.** EK entfernt die aktive Zuordnung. In der Schätzung nach Wortlängen bleibt der positive Startbeitrag neben der negativen Auskunft erhalten. In der Gegenprobe ohne diesen positiven Beitrag änderten sich die Schätzwerte aller 108 bzw. 100 geprüften Kandidaten nach dem fünften Kontakt. Die gewählten Folgefragen blieben dieselben. Den EK-Standard deshalb vor weiteren Gegenproben unverändert lassen.

Die sieben Gruppen sind bekannte Entwicklungsbeispiele, drei davon von KI-Agenten für FN2 verfasst. Es fehlen insbesondere Gruppen mit vielen wiederkehrenden **gültigen** Startankern und Fälle ohne verbleibenden Ersatzanker. Bei solchen Daten kann eine unzutreffende Lehrantwort alte Fähigkeiten beschädigen. Ein nächster Versuch sollte den Preis verdrängter regulärer Fragen berücksichtigen und prüfen, wann der Verzicht auf eine Ankerprüfung trotz Verdacht die bessere Entscheidung ist.
