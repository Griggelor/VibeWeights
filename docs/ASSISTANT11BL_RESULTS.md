# BI2/BJ2 · Wer trägt die Kosten einer sicheren Antwort?

[Vorbefund und Plan](ASSISTANT11BL_PLAN.md) · [Lernzustand](../src/vibeweights/assistant11bl.py) · [Versuch](../scripts/assistant11bl.py) · [Gegenproben](../tests/test_assistant11bl.py) · [Primärdaten](evidence/pt11/continuity11bl/assistant11bl.json) · [Folgeprobe](evidence/pt11/continuity11bl/assistant11bl_hybrid.json)

**Keine Übernahme.** Die alte Gerade brauchte außer zwei Lehrerantworten 24 goldgestützte Prüfungen. In der neuen Simulation beantwortet die Zweitquelle ausschließlich Unterrichtsfragen. Kein Profil, Warenkorb eines Nutzers oder Gesprächsinhalt wird übermittelt. Der Unterricht folgt einer festen öffentlichen Reihenfolge. Alle Daten sind erfunden, beide Stellen benutzen denselben Katalog. Sie können denselben Fehler machen. Kein Netz, kein Livelehrer, keine Änderung an Studio oder geschütztem Kern.

## Acht Sitzungen, vier Welten, zwei Profile

Die Vorgabe für die Simulation ist eine gerundete quadratische Kurve mit acht unbekannten Abweichungen von jeweils ±9 pro Welt. Der Lernende kennt die quadratische Grundform. Er passt drei Koeffizienten nach jeder akzeptierten Lektion neu an. Eingeführte Regeln, Eingabeformat und Kurs sind von außen vorgegeben. Persönliche Anpassung ist eine explizite Formatkorrektur nach Sitzung vier. Es gibt keine automatische Inferenz von Vorlieben.

Je Welt 32 öffentliche Unterrichtsbeispiele und 32 zurückgehaltene Tarifstufen. Für die Schlussprüfung erhalten beide Profile dieselben 64 Aufträge. Die Warenwerte hängen nicht von den Freigrenzen ab. Die Prüfung läuft nach Neustart in einem isolierten Python-Prozess. Der Gewichtsarm darf über seine schreibgeschützte SQLite-Verbindung keine Lektionen lesen. Die Datei enthält sie für künftiges Neulernen nach Widerruf. Nur der Elternprozess wertet die Vorhersagen gegen den Katalog aus. Die Zwischenprüfungen verändern weder Unterricht noch Modell.

| Verfahren | Porto und Format richtig | Falsch | Offen | Aufrufe je Treffer | Bytes je Treffer |
|---|---:|---:|---:|---:|---:|
| Lokal, Delegation oder einmalige Fachfrage, jeweils ohne Übernahme | 0 | 0 | 512 | – | – |
| Notiz | 256 | 0 | 256 | 1,000 | 126,73 |
| Nächste Stufe | 498 | 14 | 0 | 0,514 | 65,15 |
| Regression | 500 | 12 | 0 | 0,512 | 64,89 |
| Regression mit unverändertem Profil | 250 | 262 | 0 | 1,024 | 129,78 |

Die beiden flüchtigen Hilfen trafen im Unterricht je 128/128 öffentliche Preisentscheidungen. Die lokale Kontrolle erhielt nichts. Der Unterrichtszähler erfasst allein, ob eine Auskunft für den öffentlichen Lehrfall vorlag. Die Auskünfte werden zum Lernen auch für Stufe 57 eingeholt, obwohl beim öffentlichen Warenwert 100 das Porto ohne neue Information feststeht. Der Zähler ist kein Maß für die Zahl erforderlicher Rückfragen. Die eigentliche Abschlussprüfung verwendet Warenwerte von 10 bis 89. Alle übrigen Arme verbrauchten jeweils 128 Lehrer- und 128 Prüfantworten. Delegation kostete 40.336 JSON-Bytes in beiden Richtungen, die Facharme jeweils 32.444 mit bytegleichen Transkripten. SQLite belegte im Lauf je 28.672 Bytes inklusive leerer Seiten. CPU- und Laufzeiten einschließlich zusätzlicher Diagnoseprozesse sind pro Arm ausgewiesen. Für Zeitvergleiche nur Vorbereitung und Schlussprüfung vergleichen. Start des Interpreters vor der ersten Zeitmessung des Kindes fehlt in der CPU-Summe. Kein monetärer Kostennachweis.

**Schwellenwerte je Stufe, ohne doppelte Profile.** Nach null, vier und acht Sitzungen erzielte die Regression auf den neuen Stufen 0, 25 und 53 exakte Treffer von 128. Die nächste Stufe traf 34. In drei von vier Welten lag der Endstand vor beiden Vergleichen. In Welt 33 sank die Zahl von 10 auf 5, der Nachbar traf 12. Keine der 16 neuen Ausnahmen wurde exakt gelernt. Alte Schwellenwerte stimmten noch in 45/128 Fällen, beim Abruf in 128/128. Vier der zwölf Preisfehler betrafen alte Aufgaben. Ein Preis kann trotz falscher Grenze stimmen. Bei hypothetischen Käufen exakt an der Schwelle und eine Einheit darunter wäre je falscher Grenze einer der zwei Preise falsch. Diese Gegenrechnung erfolgt erst nach der Vorhersage.

## Explorative Folgeprobe auf vier weiteren Welten

Zuerst den aktiven Beleg verwenden. Sonst aus 16 Lektionen eine Kurve anpassen, mit 16 weiteren Lektionen den maximalen absoluten Rundungsfehler bestimmen und nur bei gleichem Porto an beiden Intervallenden schätzen. Je Arm wieder 128 Fach- und 128 Prüfauskünfte, insgesamt 32.436 Bytes. Der Hybrid belegt 32.768 Bytes. Andere Seeds, kein direkter Vergleich mit der ersten Tabelle.

| Verfahren | Richtig | Falsch | Offen | Verlust bei Fehlerkosten 1 und Enthaltung 0,1 |
|---|---:|---:|---:|---:|
| Notiz | 256 | 0 | 256 | 25,6 |
| Regression | 506 | 6 | 0 | 6,0 |
| Belegvorrang mit Intervall | 456 | 0 | 56 | 5,6 |

Der Hybrid bewahrte alle 256 alten Antworten. Die 200 geschätzten neuen Preise stimmten, die zugehörigen Grenzwerte nur 54-mal. Das sind 100 verschiedene Schätzungen bei zwei Profilen. Schon oberhalb von 6/56 Fehlerkosten pro Enthaltung gewinnt hier die Regression. Der beobachtete Vorteil hängt am Verlustmaß. Eine **beliebige** Einzelabweichung im erlaubten Wertebereich 0–100 könnte bei jeder geschätzten Stufe das richtige Porto umkehren, ohne eine Unterrichtsantwort zu ändern. Diese Gegenwelt ist allgemeiner als der Testgenerator mit genau acht Abweichungen von ±9. Auch innerhalb der vorgegebenen Kurvenfamilie gibt es Gegenbeispiele. In Welt 134 die unbeobachtete Ausnahme bei Stufe 1 zurücknehmen und stattdessen Stufe 56 von 58 auf 67 erhöhen. Alle 64 Auskünfte bleiben bytegleich. Bei Warenwert 64 wären jetzt 4 statt 0 fällig. Dasselbe gelingt alternativ bei Stufe 61 mit Warenwert 69. Die Zahl der Ausnahmen bleibt jeweils acht. Das Intervall liefert keine Garantie. Der nächste Nachweis erfordert voneinander unabhängige Quellen mit abweichenden Fehlern sowie eine vorgängig festgelegte Risikoschwelle auf neuen Welten.

## Entzug und Grenzen

Die lokale Datenbank ist die verbindliche Instanz. `advance` ersetzt oder sperrt genau eine Quellrevision, entfernt abhängige Lektionen und berechnet die Gewichte aus den übrigen Belegen in derselben Transaktion neu. Die Prüfquelle betrifft alle Lektionen. Antworten tragen Quelle, Revision, Profil und bei Schätzungen die Generation. Vor Wiederverwendung ist `current` erforderlich. Es gibt keinen gespeicherten Antwortcache. Eine neue Schätzung aus verbleibenden Quellen ist möglich. Der Entzug sperrt die Nutzung der betreffenden Quelle, keine Tarifnummer. Ein Profilwiderruf entfernt die Vorgabe und behält eine lokal pseudonymisierte Revisionsmarke. Keine physische Löschgarantie oder Absicherung gegen manipulierte Datenbankdateien und zurückgespielte Vollkopien.

Geprüft sind unter anderem verspätete Antworten, Widerruf im laufenden Aufruf, erzwungener Abbruch beim Neulernen, Profilwechsel und Neuerteilung, alte und neue Gewichte nach Prozesswechsel, gesperrte bzw. verspätete Auskunft, fehlerhafte Felder und die Gegenprobe eines übereinstimmenden Fehlers. Bei der Entwicklung fiel auf, dass eine neue nähere Notiz die vorige Nachbarantwort nicht entwertete. Die Generation ist jetzt auch dafür verbindlich. Offline-Anfragen werden vor dem ersten Aufruf abgewiesen. Die Tests verwenden den Forschungsadapter direkt.

```sh
PYTHONPATH=src:scripts python -B -m unittest discover -s tests -p test_assistant11bl.py -v
PYTHONPATH=src:scripts python -B scripts/assistant11bl.py
PYTHONPATH=src:scripts python -B scripts/assistant11bl.py --hybrid
```
