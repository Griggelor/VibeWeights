# PT11BC bis PT11BK · Was beim Weiterlernen tatsächlich hilft

26. Dezember 2026 · [Versuchsplan](PT11BC_PLAN.md) · [Nachbau und Studio](COURSE11BC.md) · [Rohdaten](evidence/pt11/questions11bc/) · [Backlog](BACKLOG.md) · [Code](https://github.com/Griggelor/VibeWeights/commit/807bd4995c402217ec4019968a8cd8d239e1aae2) · [Regression und Studio](https://github.com/Griggelor/VibeWeights/actions/runs/51981435406)

**Entscheidung.** PT11BB bleibt die Referenz. Die neue Rückfragewahl ist im Studio separat einschaltbar. Sie hilft unter einer engen Voraussetzung. Der Schüler muss bereits erkannt haben, welche Größe welche Rolle spielt. Die häufigste neue Fehlerquelle ist die sprachliche Zuordnung von Größen. Die Annahme eines dauerhaft besseren Lernverfahrens oder eines selbstskalierenden Sprachmodells ist in dieser Runde unbelegt.

Der Projektinitiator hat Ziele, Architektur und die Idee des lokal angepassten Assistenten vorgegeben. ChatGPT hat mit GitHub die Verfahren implementiert, Prüfungen entworfen, Kandidaten trainiert und Ergebnisse kontrolliert. Die Lernenden veränderten jeweils nur die im Einzelbericht ausgewiesenen Gewichte oder Verhaltensweisen. Aufgabenfamilien, Kostenrahmen und Prüfmaßstäbe kommen von außen.

## BC1 bis BC3 · Wo die Antwort verloren geht

Am [bisherigen Kind](PT11BB_RESULTS.md) stimmen nach isoliertem Neustart alle 378 früheren Auswahlen mit dem Archiv überein. Das sind reproduzierte Entscheidungen, einschließlich früherer Fehler. Die 72 bekannten Aufgaben und zwölf fremden Fälle blieben Diagnosematerial. [Einzelfälle und Gegenproben](evidence/pt11/questions11bc/audit11bc.json) trennen direkt aufgerufene Fähigkeit, Wahl, tatsächlichen Gewichtszugriff, Handlung und Ausgabe. Wo kein Zugriff oder keine Ausgabe beobachtbar war, bleibt die jeweilige Bewertung leer.

| Bedingung auf 72 Fachfragen | Richtiger Weg | Richtige Direktantwort |
|---|---:|---:|
| Unverändert | 60 | 35 |
| Deutsche JSON-Anweisung vor oder nach der Frage | 56 | 31 |
| Englische JSON-Anweisung im Sprachwechsel | 59 | 25 |
| Abgetrennte Randanweisungen, jede der acht Bedingungen | 60 | 35 |

Alle 72 direkten Fachrechnungen lagen mit maximalem Fehler 0,01212 innerhalb der Toleranz 0,03. Die vier verlorenen Wege betreffen Fälle 1, 31, 35 und 69. In Fall 53 wechselte ein falscher Weg zu einem anderen falschen Weg. In den Fällen 20, 50, 65 und 67 entfiel stattdessen eine richtige Direktantwort. Eine umgelenkte Gewichtslesestelle und eine fehlerhafte Wiedergabe wurden unabhängig erkannt. Die getrennte Darstellung stammt vom neuen Ausgabemodul. Die alte BB-Auswahl nimmt weiterhin zwei der zwölf fremden Aufgaben an. Eine abgetrennte Formatanweisung behebt diesen Fehler nicht.

## BC4 · Welche Angabe fehlt?

Vor dem Training wurden [Vergleich und Grenzen festgeschrieben](https://github.com/Griggelor/VibeWeights/commit/c28389d1e5b92d3cfe03d34512e9bf1077ffe266). Aus 192 Übungsszenen mit bedingten Regeln entstanden 318 einzeln aufgelöste Versuche. Fünf Koeffizienten sagen aus der Änderung möglicher Ergebnisse vorher, welche Rückfrage zu einer eindeutigen Lösung führt. Die Gewichte lernen weder Sprache noch Physik. Die Möglichkeiten und ihre gleichmäßige Anfangsverteilung sind vorgegeben. Die Rechnung zur Messnotiz benutzt die echte BB-Vorschrift, Fahrt und Versand verwenden explizite Regeln.

Auf einer dritten Regel mit 96 Entwicklungsfällen lösten Schwelle, vollständiges Durchrechnen und gelernte Auswahl jeweils 60 Fälle. Die Schwelle 0,1 brauchte 80 statt 92 Auskünfte und wurde deshalb vor der Bestätigung [als Vergleich eingefroren](https://github.com/Griggelor/VibeWeights/commit/805876ed4295b2f612a28f8d90a55b41970fcd15). Die Schwelle bezieht sich auf den Informationsgewinn einer Angabe. Der ursprüngliche Abstand der BB-Sprachauswahl bleibt im Messlabor unverändert.

### Erste Bestätigung in der kontrollierten Sprache

| Wahl bei höchstens einer Auskunft | Messnotiz | Fahrt | Versand | Mittel über Familien |
|---|---:|---:|---:|---:|
| BB-Messnotiz im ursprünglichen Eingabeformat | 48/63 | – | – | – |
| Erste Lücke | 63/63 | 59/59 | 50/63 | 93,12 % |
| Zufällige Lücke | 62/63 | 56/59 | 54/63 | 93,01 % |
| Vorab gewählte Schwelle | 63/63 | 59/59 | 50/63 | 93,12 % |
| Größter Anteil eindeutig lösbarer Folgezustände | 63/63 | 52/59 | 63/63 | 96,05 % |
| Gelernte Auswahl | 63/63 | 59/59 | 63/63 | 100,00 % |

**Der gesamte Gewinn gegenüber der Schwelle stammt aus 13 Versandfällen.** Die anderen Familien blieben gleich. Das sind 6,88 Prozentpunkte über der vorab gewählten Kontrolle. Gegen die nachträglich stärkste einfache Regel sind es nur 3,95 Punkte. Die vorab gesetzte Fünf-Punkte-Grenze wird gegenüber der ausgewählten Schwelle überschritten. Der Befund gilt ausschließlich für diesen Pilotversuch.

- 288 Szenen umfassen 240 gültige Aufgaben, 24 unbekannte Regeln und 24 fachfremde Fälle. 185 der gültigen Aufgaben waren im Budget lösbar. 86 gelöste Fälle brauchten keine Auskunft. Bei den übrigen 154 gültigen Fällen wurde je eine Auskunft eingeholt, 99 wurden dadurch gelöst und 55 blieben offen. Die Schwelle brauchte insgesamt 153 Auskünfte. Gleiche Obergrenze, verschiedene tatsächliche Nutzung.
- Keine falschen direkten Ergebnisse, unnötigen Nachfragen bei bereits eindeutiger Lösung oder angenommenen Fremdfälle in der kontrollierten Sprache. Die Quelle gab nur das erfragte Feld preis. Empfänger und Fragenausgabe wurden vor der Antwort überprüft. Bei zwei Auskünften, wenn nötig, löste der Dialog alle 240 gültigen Aufgaben mit 209 Auskünften. Vollständige Lösungshilfe benötigte 288 Felder.
- Der Originallauf von BB ist auf die Messnotiz beschränkt, unpassende Anfragen außerhalb dieses Eingabepfads sind ausgenommen. Seine acht nicht unterstützten Fremdtexte zählen nicht als richtige Ablehnungen. Die zusätzlichen Regelsprachen sind keine gemessenen BB-Fähigkeiten.
- Nach Entfernung der Formatwünsche waren 96, 86 bzw. 90 verschiedene Eingaben sichtbar. Hinter derselben unvollständigen Eingabe können verschiedene Auskünfte stehen. Die Szenen sind voneinander abhängig. Drei Familien und ein gemeinsamer Elternstand tragen kein belastbares 95-Prozent-Intervall über unabhängige Populationen. [Messwerte, Nebenverluste und Zeiten](evidence/pt11/questions11bc/study11bc.json).

### Freie Formulierungen

Die erste, vor der Auswertung unbekannte Textprobe des zweiten Autors ergab **0 von 9** fachlichen Fällen und drei korrekte Ablehnungen. Danach wurden diese Texte als Entwicklungsmaterial für einen [eigenen regelbasierten Leser](READING11BC_PLAN.md) verwendet. Auf den Entwicklungstexten erreicht dieser 9 von 9. Der ursprüngliche Versuch bleibt unverändert reproduzierbar.

| Neue Texte | Eingefrorene Grammatik | Zusätzlicher Leser | Falsche Direktantworten des Lesers | Korrekte Ablehnungen |
|---|---:|---:|---:|---:|
| Autor B | 0/9 | 8/9 | 0 | 3/3 |
| Autor C | 0/9 | 5/9 | 1 | 3/3 |

Der Leser hielt in C6 die Untergrenze der Versandregel für den Warenwert. Er gab null Euro an, obwohl der Bestellwert fehlte. Weitere Fehler betreffen die Umschrift von „gleichmäßig“, die Zuordnung zweier Zeiten sowie mehrfache Grenzangaben. Diese Autoren wurden nach der Prüfung nicht zur Optimierung verwendet. Die 13 Treffer umfassen richtige Ergebnisse und die richtige Handlung „Rückfrage“. Die genaue Frage wurde in dieser Folgeprobe nicht bewertet. **Der Leser bleibt außerhalb des Studios.** [Auswertung](evidence/pt11/questions11bc/reading11bc.json)

## Nachgelagerte Versuche

| Versuch | Entscheidender Befund |
|---|---|
| [BD1 und BD2](REPAIR11BD_RESULTS.md) | Gewichtete Erfahrungen übertrafen reine Erfolge in einem von vier Läufen. Das Ausblenden von Kontext verstärkte auch falsche Wechsel. Der begrenzte Kontrast erzielte dieselben Trefferzahlen wie Reflexion allein. |
| [BE1 und BG1](LEARNING11BE_RESULTS.md) | Vier Reflexionsschritte senkten bei kleinen Änderungen die Trefferquote von 91,09 auf 89,29 % und erhöhten sie bei großen von 55,82 auf 59,99 %. Träume schlugen echte Wiederholung jeweils in 4 von 24 Linien. |
| [BF1](RETENTION11BF_RESULTS.md) | Addition verlor vier frühere Treffer, sequenzielles Training acht. Beide erzielten 786 richtige Endausgaben bei 1152 Wertungen. |
| [BF2](MERGE11BF_RESULTS.md) | In der eigenen NumPy-Variante beeinflussten ungenutzte Singulärrichtungen das Ergebnis. Vier aktive Richtungen stabilisierten es. Kein Vorteil gegenüber Gleichverteilung. |
| [BG2](EVOLUTION11BG_RESULTS.md) | Nach drei Übergängen schlug die gelernte Übungswahl auf frischen Schülern weder Neusuche noch einfache Fehlerwahl. |
| [BH1](SOCIAL11BH_RESULTS.md) | Kopie und Einzelkopf erzielten je 269/384. Der zusätzliche Kopf trug zu elf Gewinnen und fünf Verlusten gegenüber seiner Entfernung bei. |
| [BH2](SOCIETY11BH_RESULTS.md) | Freie Wahl mit beiden Kommunikationswegen erreichte 66,78 %, der feste Ring 66,84 %. Die ursprüngliche Tauschkontrolle verriet durch die Aufgabenreihenfolge die Klasse und wurde korrigiert. |
| [BI1](LANGUAGE11BI_RESULTS.md) | Der kleine Wortgenerator erreichte im Primärlauf schon vor der Anpassung 80/80. Bei einer zusätzlichen Störung stieg die Leistung mit Kontrast von 4 auf 69. Erneutes Lesen zur Laufzeit erreichte 80. |
| [BI2 und BJ2](ASSISTANT11BI_RESULTS.md) | Bei vorgegebener linearer Regelfamilie genügten zwei geprüfte Auskünfte für 24 Aufträge. Eine Ausnahme widerlegt die allgemeine Übertragbarkeit. |
| [BJ1](REPLAY11BJ_RESULTS.md) | Ohne Wiederholung 263/384, mit fester oder fehlerbasierter Wiederholung 260/384. Die Halbierung des Speichers der Faktoren durch Float32 ist nur im CPU-Versuch geprüft. |

## BK1 · Was nach einer Unterbrechung übrig bleibt

Die [Integrationsprobe](CONTINUITY11BK_PLAN.md) führte den Studio-Schüler 16521 von Schritt 8192 bis 8256 fort. Auf fehlende Achse folgte nach der Antwort X eine Wahrscheinlichkeit von 0,9. Die Korrektur des Vorzeichens auf Minus blieb nach neuem Öffnen mit 0,1 erhalten. Der Wert entstammt der korrigierten Notiz.

Im ersten Fehlerversuch blieb nach einem Abbruch zwischen Gewichten und Katalog eine verwaiste NPZ-Datei zurück. Nach der Reparatur ließ weder der simulierte Schreibfehler noch der Ausfall des Katalogschritts eine Teildatei zurück. Beide wiederholten Blöcke erreichten dieselbe vollständige Prüfsumme wie beim ungestörten Lauf. Das deckt abgefangene Schreibfehler ab. Ein harter Stromausfall war kein Bestandteil des Tests.

**Die durchgängige Linie scheitert noch am Elternbezug.** Die 64 freien Schritte betrafen alle sechs Übungsbereiche. Keine neue Rechenvorschrift wurde aufgenommen. Nach beiden Blöcken deaktivierte Studio wie vorgesehen den Zugriff auf das an 8192 gebundene Labor. Der Widerruf am Ursprung hielt nach erneutem Öffnen. [Protokoll](evidence/pt11/questions11bc/study11bk.json). Die Vererbung eines besseren Verfahrens und die autonome Auswahl eines Wachstumsgewinners konnten damit in dieser Linie nicht gezeigt werden.

**Nächste Runde.** Einen Nachfolger auf einer privaten Kopie explizit neu prüfen. Den eingefrorenen Laborstand separat aufrufen, die Berechtigungen jeder Quelle mitsamt ihren abgeleiteten Ergebnissen versionieren und nur belegte Zugriffe übernehmen. Dazu neue Autoren für sprachliche Rollenwechsel, Grenzwerte und Korrekturen zurückhalten. Den Zielrechner erst nach dieser Prüfung für größere Läufe verwenden.
