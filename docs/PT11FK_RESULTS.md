# PT11FK · Was lernt das Netz aus den Folgen seiner eigenen Entscheidung?

[Vorabplan](PT11FK_PLAN.md) · [Kostenergänzung](PT11FK_COSTS.md) · [Lernkopf](../src/vibeweights/outcome11fk.py) · [Versuch](../scripts/outcome11fk.py) · [Tests](../tests/test_outcome11fk.py) · [Rohdaten](evidence/pt11/feedback11fk/outcome11fk.json) · [Gegenrechnung](evidence/pt11/feedback11fk/verify_outcome.py)

**Das Lernen aus verzögerten Einzelbeobachtungen funktioniert im Versuch. Der Vorteil der Auswahl ist instabil.** Gegen feste Aufteilung gewinnt FK bei identischen Kosten 19 Starts und verliert acht. Gegen gemeinsame Planung gewinnt er nur zehn und verliert 16. Die Startnummern 443 und 447 liefern zusammen 779 Punkte Vorsprung bei einem Gesamtabstand von 314. Ohne diese beiden kehrt sich das Vorzeichen um. Das Hauptziel ist verfehlt. Keine Übernahme in die Population.

## Was beobachtet der Kopf?

Die bisherigen Köpfe FA und FE schätzen den Ertrag gemeldeter Zweifel und eigener Prüfungen. Daraus entstehen vor jedem Kontakt zwei Angebote. Die feste Aufteilung reserviert bis zu vier Einheiten für Meldungen und zwei für eigene Fragen. Der gemeinsame Plan lässt beide Arten um die tatsächlich geplanten Ausgaben konkurrieren. Die [Kostenergänzung](PT11FK_COSTS.md) hält auch den einmal günstigeren Plan als eigene Kontrolle fest. Von den vorgegebenen Handlungen Behalten, Aussetzen, Kontrollieren und Neuunterricht kosten nur die letzten beiden eine bzw. zwei Einheiten.

Der Projektinitiator verlangt selbstständige Auswahl und geschützte Kernfähigkeiten. Die Versuchsleitung gibt die simulierte Welt, Vergleichspläne, Preise, Zufallsverfahren und Merkmale vor. Der neue Kopf lernt den Nutzwert einer Handlung pro Zuordnung. Er summiert geschätzte Unterschiede nur für die Stellen, an denen die Vorschläge voneinander abweichen. Die 16 Merkmale enthalten unter anderem die bisherige Nutzung, Widerspruchsgeschichte, geschätzte Nachfrage und Herkunft der Initiative. Namen, Start, Aufgabenschlüssel und Profil dienen der Zuordnung, gehen aber nicht in die Bewertung ein.

- Je Start 16 Festlegungen auf Kopien, vier Lehrverläufe mal vier Profile. Bei Gleichstand feste Aufteilung. Zwei der acht gleich wahrscheinlichen Ziehungen wählen direkt je einen Weg, die anderen sechs folgen dem Modell. Von 768 Wahlen auf Starts 368–415 entfallen 434 auf Aufteilung und 334 auf gemeinsame Wahl. 181 Ziehungen erkunden, davon 92 entgegen der aktuellen Präferenz. In 156 Fällen sind beide Pläne identisch.
- Nur der gewählte Plan läuft. Von 1.854 abweichenden Positionen werden 820 erfasst. 87 ganze Rückmeldepakete fehlen, sonst wird je Position mit Wahrscheinlichkeit 1/2 geprüft. 173 erfasste Positionen werden nie gebraucht. Null Nutzungen ergeben den Zielwert null. Unbeobachtete Positionen liefern keine Lernzeile. Die 157 beobachteten Aussetzungen haben definitionsgemäß den Wert null. Es bleiben 261 Beibehaltungen, 303 Überprüfungen und 99 neue Belehrungen. Nur bei tatsächlicher Antwort und Nutzung fordert der Simulator ein Richtigkeitsurteil an.
- Ziele sind spätere richtige Anwendungen minus viermal falsche. Ab Start 400 wechselt die Nachfrage im Verlauf. Die Bewertung kommt zwei Starts verzögert. Die Auswahlwahrscheinlichkeiten 7/8 und 1/8 führen zu relativen Gewichten eins und sieben. Der gemeinsame Faktor der gleichartigen Stichproben und Ausfälle ist konstant. Das setzt den hier simulierten zufälligen Ausfall voraus. Bei systematisch fehlendem Feedback wäre dieser Ausgleich unzureichend.
- Drei lineare Schätzungen mit quadratischer Regularisierung 16. Der Kopf speichert pro Handlung ganzzahlige Produktsummen aus auf 1/1.024 gerundeten Merkmalen, löst die Gleichung bei Bedarf und rundet Gewichte auf neun Nachkommastellen. Der Zwischenstand nach 24 Starts umfasst 12.225 Byte und 32 offene Vorgänge. Ein neuer Prozess verarbeitet die fällige Lieferung bytegleich zum weiterlaufenden Prozess. Nach Abschluss 5.930 Byte Lernzustand. Der separate Prüfprozess bekommt nur den 584 Byte großen neuen Kopf mit 48 Gewichten und seine Prüfsumme übergeben. Er stellt FA und FE wieder her und liest für die Kontrolle den früheren FF2-Kopf.
- Aufwand je Lernlauf zusätzlich zu 574 und 576 Einheiten für FA und FE sind 4.455 Einheiten einschließlich 1.286 selbst angestoßener Prüfungen. 395 bezahlte Antworten fehlen. Hinzu kommen 396 simulierte Kontrollkontakte für spätere Urteile. FF2 benötigte zuvor 3.028 Einheiten für gepaarte Daten. Die unterschiedlichen Unterrichtsumfänge erlauben keine Aussage über überlegene Lerneffizienz. Die sieben Kontrollwege der FK-Prüfung verbrauchen zusammen weitere 20.920 simulierte Einheiten, ohne an den Lerner zurückzufließen.

## Prüfung auf 32 weiteren Starts

Starts 416–447 mit 512 Fällen und je 640 Anwendungen. Jede Tabellenzeile umfasst dieselben 327.680 Anwendungen je Nachfrage. Die zwei Nachfragefolgen bewerten dieselben festgelegten Modelle. Bezahlte Einheiten, eigene Kontrollfragen und ausgefallene Antworten beziehen sich auf die einzelne Ausführung je Weg. Gewinn, Gleichstand und Verlust bezeichnen den Abstand von FK zum jeweiligen Verfahren über ganze Starts. Die letzte Spalte streicht je Vergleich die beiden größten Vorteile von FK und summiert die übrigen 30 Differenzen.

| Weg | Bezahlt / eigene / fehlen | Richtig | Falsch | Ø netto | G / U / V | Abstand | Ohne zwei |
|---|---:|---:|---:|---:|---:|---:|---:|
| FK | 2.951 / 1.051 / 309 | 121.229 | 3.113 | 212,455 | – | – | – |
| Aufteilung | 2.951 / 1.024 / 302 | 121.021 | 3.213 | 211,268 | 19 / 5 / 8 | +608 | +426 |
| Gemeinsam gleich teuer | 2.951 / 629 / 312 | 122.619 | 3.539 | 211,842 | 10 / 6 / 16 | +314 | −465 |
| Gemeinsam gedeckelt | 2.950 / 630 / 313 | 122.613 | 3.539 | 211,830 | 10 / 6 / 16 | +320 | −459 |
| Gemeinsam bis sechs | 3.070 / 743 / 334 | 122.592 | 3.502 | 212,078 | 12 / 3 / 17 | +193 | −586 |
| FF2 | 2.979 / 712 / 310 | 122.354 | 3.350 | 212,801 | 14 / 1 / 17 | −177 | −453 |
| FE | 3.068 / 403 / 333 | 123.342 | 4.058 | 209,199 | 15 / 0 / 17 | +1.667 | +734 |

FK wählt 390-mal die Aufteilung und 122-mal den gemeinsamen Plan. Der Abgleich aller 768 Lernentscheidungen fand einen Rückfall auf die Aufteilung bei 383, collapse, kin mit drei gegenüber vier Einheiten. Die einzige Abweichung zwischen gleicher Obergrenze und gleichem Verbrauch in der Prüfung ist 425, collapse, kin mit drei gegenüber vier Einheiten. Das Zurückfallen auf die Aufteilung erhält in diesem Fall sechs zusätzliche richtige Anwendungen. Die beiden ersten Gesamtläufe brachen an dieser Grenze ab. Die Prüfung umfasst nach der Ergänzung weiterhin alle Starts.

| Bei Nachfragewechsel | Richtig | Falsch | Ø netto | G / U / V | Abstand | Ohne zwei |
|---|---:|---:|---:|---:|---:|---:|
| FK | 86.585 | 3.215 | 143,994 | – | – | – |
| Aufteilung | 86.455 | 3.343 | 142,740 | 18 / 7 / 7 | +642 | +409 |
| Gemeinsam gleich teuer | 87.668 | 3.715 | 142,203 | 15 / 5 / 12 | +917 | +314 |
| Gemeinsam gedeckelt | 87.662 | 3.715 | 142,191 | 15 / 5 / 12 | +923 | +320 |
| Gemeinsam bis sechs | 87.610 | 3.601 | 142,980 | 15 / 4 / 13 | +519 | −84 |
| FF2 | 87.490 | 3.674 | 142,176 | 18 / 1 / 13 | +931 | +456 |
| FE | 88.167 | 3.939 | 141,428 | 20 / 0 / 12 | +1.314 | +608 |

Bei wechselnder Nachfrage ist der Vorsprung breiter. Die Entscheidung wurde bereits vor dem Wechsel getroffen. Eine laufende Anpassung während dieser Prüfung ist damit nicht belegt.

| Selten, ein oder zwei Nutzungen | Üblich richtig / falsch / offen | Wechsel richtig / falsch / offen |
|---|---:|---:|
| FK | 7.067 / 425 / 29.628 | 8.525 / 432 / 28.723 |
| Aufteilung | 7.075 / 428 / 29.617 | 8.537 / 447 / 28.696 |
| Gemeinsam gleich teuer | 7.132 / 496 / 29.492 | 8.604 / 487 / 28.589 |
| Gemeinsam gedeckelt | 7.131 / 496 / 29.493 | 8.603 / 487 / 28.590 |
| Gemeinsam bis sechs | 7.117 / 477 / 29.526 | 8.601 / 469 / 28.610 |
| FF2 | 7.113 / 496 / 29.511 | 8.590 / 491 / 28.599 |
| FE | 7.146 / 514 / 29.460 | 8.656 / 515 / 28.509 |

## Grenzen des Nachweises

Die Rückmeldung war anfangs nur an Position und Handlung gebunden. Ein gleichartiger Eintrag aus einer anderen Entscheidung wurde angenommen. Jetzt muss jeder Eintrag die Vorgangskennung tragen. Die unabhängige Gegenprüfung vertauschte außerdem eine gekaufte Bestätigung am gemeinsamen Platz null bei 368, stable, routine. Der unveränderte Rat mit verfälschter Antwort genügte zunächst zur Ausstellung eines neuen Belegs. Der Test scheiterte vor der Reparatur. Die Ausführung rekonstruiert nun vor der Bewertung den gesamten Rat aus den bezahlten Antworten und vergleicht seine Bytes. Kein zweiter Lehrkontakt. Eine Abweichung beendet den Versuch. Bereits ausgeführte Käufe werden dabei nicht erstattet.

Der Host muss weiterhin die letzte Version, die wahre Herkunft eines Belegs und die Uhr sichern. Die Prüfung erkennt keine gemeinsam gefälschte Geschichte. Eine simulierte Beschwerde kann mit der tatsächlichen Richtigkeit korrelieren. Das ist das beabsichtigte Eingangssignal. Mehrere Profile teilen Aufgaben und Zufallszahlen. Nur die Starts werden als Einheiten für Gewinn und Verlust betrachtet. Das Modell hat keine neuen Handlungsarten erfunden. Die [Folgeprüfung FQ](PT11FQ_RESULTS.md) untersucht auf neuen Starts, ob die Zuordnung der Bewertungen für die Wahl tatsächlich nützlich ist.

[Nachbau und Testprotokoll](COURSE11FK.md). Der Archivprüfer berechnet Auswahlziehungen, Paketverluste, Zahl der Stichproben, Ausgaben, Kontrollwahl und Ergebnisstatistik aus dem Bericht nach. Die inhaltliche Bindung an konkrete Angebote und die Wirkung der Kontakte erfordern die erneute Ausführung.
