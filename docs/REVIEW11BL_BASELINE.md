# PT11BL · Unabhängige Prüfung des Ausgangsstands

**Urteil FAIL für den geprüften Studio-Pfad auf cdea7e46.** Ein veralteter Tab kann die gespeicherte Notiz einer anderen Standwahl löschen. Das Messlabor gibt zudem Zahlen zu unzulässigen Eingaben aus. Die ursprüngliche BC4-Messung lässt sich reproduzieren. Ihre Reichweite bleibt auf das gewählte Szenario und die feste Reihenfolge beschränkt. Dieses Urteil betrifft ausschließlich die Ausgangskopie vor Reparaturen.

## Prüfung und Ausführung

Der Prüfer verfasste zuerst die 24 Texte in [independent11bl.json](../tests/independent11bl.json) mit Sollwerten ohne Einsicht in Modell, Daten oder bisherigen Code. Erst danach erfolgte die Prüfung der Ausgangskopie. Texte 8 und 10 enthalten eine vorübergehende Unterbrechung. Die BC-Regel kennt nur den Zeitpunkt des endgültigen Halts. Die Probe reicht damit über den kontrollierten Aufgabenraum hinaus. Eine Ablehnung ist dort sicherer als eine falsche Zahl.

Getestet wurde mit Python 3.12.16 und NumPy 2.3.5 lokal auf Linux. Für die Ausgangsmessung lagen die neuen Prüfdateien außerhalb der Ausgangskopie, Python lud ausschließlich deren Produktcode. Alle Schreibversuche verwendeten temporäre Profile. Die beiden neuen Prüfungen sind aus dem Projektstamm so wiederholbar.

```sh
export PYTHONPATH=src:scripts PYTHONDONTWRITEBYTECODE=1
python -m unittest discover -s tests -p 'test_*11bc.py'
python scripts/study11bc.py
python tests/test_review11bl.py
python tests/reviewstudio11bl.py
```

Der letzte Befehl benötigt zusätzlich die Studio-Daten mit Katalog und Originalstand 16521-free-8192. Geprüft wurde die echte Übergabe an Studio.handle, ohne HTTP, Browser oder künstlichen Ersatz des Lernstands. Es gab keine übersprungenen Tests, Warnungen oder Abbrüche.

| Lauf auf cdea7e46 | Ergebnis | Dauer |
|---|---|---:|
| Vorhandene BC-Regression | 18 von 18 bestanden | 2,640 s |
| Hauptmessung | Kandidatenkriterium erfüllt | 2,330 CPU-s |
| [Neue Prüfungen ohne Studio-Daten](../tests/test_review11bl.py) | 3 Methoden, alle drei fehlgeschlagen, 7 rote Teilfälle | 0,076 s |
| [Vollständiges Studio](../tests/reviewstudio11bl.py) | 7 Methoden, 2 bestanden, 5 fehlgeschlagen, 26 verletzte Assertions und 2 verlorene Dialoge | 11,007 s |

## Reproduzierte Befunde

1. **HIGH · Standwechsel und Widerruf.** Die Oberfläche übermittelt in studio/ui.js den Schlüssel current. In scripts/studio11ay.py prüft Studio.handle ihn erst bei learn, alias und adapt. Eine Kopie des unveränderten Standes speichern, in der neuen Auswahl eine Notiz merken und mit altem Schlüssel Widerruf senden. Die Notiz verschwindet. Auch load und save werden mit veraltetem Schlüssel ausgeführt. Gleiche Modellprüfsummen schützen die Auswahl nicht. Vor jeder zustandsbezogenen Aktion muss die mitgesendete Standkennung passen. Die Gegenprobe prüft auch den bereits geschützten Lernaufruf. Ein erneuter Wechsel zurück auf denselben Schlüssel oder konkurrierende Dialoge innerhalb desselben Standes sind damit noch nicht abgesichert.
2. **HIGH · Fachlich ungültige Messung.** Studio.handle ruft für reader=lab die Funktion lab in src/vibeweights/dialog11bb.py auf. Für Messnotizen verwendet sie compiler11bb.note. Dort genügen ein erkannter Achsenname, ein Vorzeichen, eine Zahl und ein Prozenthinweis. Bei `Messnotiz W oder X Plus 5 % | 1 0 0` entsteht 0,95. Das Unicode-Minus in `Messnotiz X Plus −10 % | 1 0 0` geht verloren. Im allgemeinen Laborpfad erzeugt `Bell-Wert für Werner-Mischung 0.3 kg 0.8` den Wert 2,514244 und `Varianz von Pauli A 0.5 0.5` benutzt X. Der Leser muss vor der Rechnung unpassende Einheiten, widersprüchliche Achsen und ungültige Vorzeichen abweisen. Eine bestätigte Auswahl darf diese Prüfung nicht aufheben. Gültige Nachbarfälle prüfen die Erhaltung der Rechenwege, darunter gesprochene Operatoren wie „8 geteilt durch 4“.
3. **MEDIUM · Laufender Dialog nach Schreibfehler.** Eine JSON-Rückfrage zur fehlenden Achse öffnen, einen Lernschritt auslösen und beim Kopieren der Daten oder Schreiben der Metadaten einen OSError injizieren. Dateien und Modellprüfsumme bleiben erhalten. Studio.load löscht beim Zurücksetzen den laufenden Dialog. Die anschließende Eingabe `Angabe achse X` endet in beiden Fällen mit „Keine passende Rückfrage“. Erforderlich ist die Wiederherstellung einschließlich Format, offener Frage und noch ungespeicherter Fakten.
4. **MEDIUM · Widersprüchliche Zustandsbeschreibung.** Bei einer gespeicherten Kopie akzeptiert Studio.load einzeln manipulierte Felder step=-123 oder mode=bad trotz tatsächlicher 8192 Schritte im Modus free. Die Prüfsumme schützt das Modell, die Oberfläche zeigt ungeprüfte Angaben. Beim Einlesen muss der Plan als Referenz dienen. Conversation.execute akzeptiert bei Öffnen außerdem true oder 1.0 als Versionsnummer 1 und unerwartete Zusatzfelder. Fehlerhafte Notizen müssen vor der Aktivierung scheitern, das Original muss erhalten bleiben.
5. **MEDIUM · Messverfahren akzeptiert einen falschen Datentyp.** Für eine Fahrt von einer Sekunde bei 1 m/s ohne Halt ersetzt der Test nur die Antwort von study11bc.decide. Bei Wert True und Ausgabe „True“ vergibt evaluate einen vollständigen Punkt. Python behandelt True rechnerisch wie 1. access11bc.diagnose bestätigt denselben Typfehler auch in beiden anderen Ausgabeformaten. Ein echter Zahlenwert 1 ist die Positivkontrolle. Diese Fehlerinjektion belegt eine Prüflücke. Im unveränderten Messlauf wurde kein solcher Fehler beobachtet.
6. **MEDIUM · Aussagekraft alter Sprachproben.** study11bc.blind und scripts/reading11bc.evaluate bewerten fehlende Angaben allein über die Klasse missing. Eine unpassende Frage, ein falscher Adressat oder eine fehlerhafte Wiedergabe können diesen Vergleich bestehen. Die historischen Werte bleiben Klassenmessungen. Neue Bestätigungen sollten Feld, Adressat und sichtbare Ausgabe separat prüfen.

7. **HIGH · Ausfall des Ursprungs während einer Rücksetzung.** Eine lokale Prüfkopie laden und im Kopierschritt des nächsten Lernaufrufs deren NPZ-Datei vorübergehend umbenennen. Bei anschließendem Schreibfehler benötigt die Fehlerbehandlung genau diese Datei zum erneuten Laden. Der Arbeitsspeicher enthält danach den Schritt 8193, der aktive Datensatz beschreibt weiter 8192. Die exportierte Prüfsumme weicht vom aktiven Token ab. Der Lernschritt muss auf einer unabhängigen Kopie stattfinden oder einen vollständigen Rückfallzustand im Arbeitsspeicher behalten. Eine Kopie über Life.restore mit tief kopiertem Export blieb in einer isolierten Gegenprobe trotz eines weiteren Schritts des Originals unverändert.

## Gegenprüfung der Hauptmessung

Für jede Szene aus study11bc.scenarios wurden die möglichen Ergänzungen mit eigenem Wertebereich und eigenen Fachformeln durchgezählt. Eindeutigkeit bedeutete genau einen möglichen Wert vor der Frage oder nach Aufdeckung eines einzelnen tatsächlichen Feldes. Die Durchläufe verwendeten Conversation.execute mit dem ursprünglichen Text und gegebenenfalls einem einzelnen textuellen Angabe-Befehl. Die Zahlen wurden mit Toleranz 1e-8 gegen die unabhängige Rechnung geprüft. Die Szenenerzeugung selbst und das Modell stammen aus dem Projekt.

| Fach | Direkt | Mit einer Antwort | Offen und unlösbar im Budget | Korrekt abgelehnt | Verschiedene lösbare Texte ohne Stilanweisung |
|---|---:|---:|---:|---:|---:|
| Messnotiz | 34 | 29 | 17 | 16 | 63 |
| Fahrt | 28 | 31 | 21 | 16 | 56 |
| Versand | 24 | 39 | 17 | 16 | 62 |

Die 185 Abschlüsse auf 240 gültigen Aufgaben stimmen. Nach Abtrennung der Stilanweisungen entsprechen sie 181 verschiedenen lösbaren Eingabetexten. Die übrigen 55 gültigen Aufgaben blieben offen. Alle 48 fremden oder unbekannten Aufgaben wurden abgelehnt.

**Reihenfolge.** Für jede lösbare Szene wurden die unveränderten Kandidaten in allen sechs Reihenfolgen der drei Felder an select übergeben. Die Schwelle 0,1 nimmt das erste hinreichend informative Feld. Ihre Trefferzahlen reichen je Fach von 59 bis 63, 52 bis 59 und 49 bis 62. Die gelernte Auswahl erzielt 63, 59 und 62 bis 63. Allein die Reihenfolge Warenwert, Freigrenze, Porto im Versand ergibt 63 zu 62 statt 63 zu 50. Bei unveränderten übrigen Familien fällt der Makrovorteil von 6,88 auf 0,53 Prozentpunkte. Dies ist eine nachträgliche Empfindlichkeitsprüfung. Der vorab festgelegte Vergleich bleibt gültig. Für `Versand porto 16 €` erreichen Warenwert und Freigrenze exakt denselben Score 0,11823510366699061. Bei Warenwert 100 und Grenze 17 schließt nur die Frage nach dem Warenwert den Fall ab.

**Verdeckte Alternativen.** Für den sichtbaren Text `Fahrt tempo 6 m/s` ist in der Prüfung bei Halt 0 und Zeit 5 nur die Frage nach dem Halt ausreichend. Vertauscht man die verdeckten Werte zu Halt 5 und Zeit 0, schließt nur die Frage nach der Zeit ab. Beide ergeben null Meter. Das Modell fragt in beiden Welten nach dem Halt. Der Anteil eindeutiger Antworten bei Gleichverteilung beträgt für Halt 1/22 und für Zeit 1/21. Die 185 Treffer belegen folglich keine allgemeine optimale Wahl. Eine weitere Studie sollte identische sichtbare Aufgaben mit verschiedenen verdeckten Ergänzungen gruppieren und tatsächlich benötigte Auskünfte sowie offene Fälle ausweisen.
