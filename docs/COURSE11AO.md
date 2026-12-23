# PT11AO · Was ein Schüler gelernt hat und wie wir es prüfen

23. Dezember 2026 · [Vorab festgelegter Messplan](PT11AO_PLAN.md) · [Ergebnisse](PT11AO_RESULTS.md) · [Messdaten](evidence/pt11/inquiry11ao/)

## Drei verschiedene Fragen

Kann man eine bestimmte Information aus den inneren Einheiten auslesen? Kann der Schüler sie über seine bestehenden Ausgänge nutzen? Und lernt ein neuer Schüler mit diesen Gewichten oder mit der weitergegebenen Unterrichtsmethode schneller? Dafür sind unterschiedliche Versuche nötig. Ein neuer Leser kann etwas Nutzbares aus einer Darstellung gewinnen, das der Schüler selbst bisher nie ausdrücken konnte. Umgekehrt kann der neue Leser einen Teil der Aufgabe selbst lösen.

## Rückblick auf PT11AN

Die [Wiederholung](../scripts/observe11ao.py) bildet die vier aktiven Verläufe und ihre zyklischen Vergleiche nach. Die aktiven Entscheidungen müssen einzeln, die Fragenfolgen und früheren Ergebnisse in beiden Verfahren exakt mit der korrigierten Evidenz aus [PT11AN](PT11AN_RESULTS.md) übereinstimmen. Zur Verfügung stehen die Zustände nach der Grundausbildung, bei 72 und bei 144 Entscheidungen. Jede Prüfung arbeitet auf einer eingefrorenen Kopie.

Die [neuen Proben](../src/vibeweights/probe11ao.py) vergleichen die 32 aktiven verborgenen Einheiten, die sechs Ausgangswahrscheinlichkeiten und die bereits vorverarbeiteten 512 Eingaben. Hinzu kommen zufällige Gewichte und der Grundzustand mit der jeweils aktuellen Belegung der Wege. Die Eingaben enthalten bereits von uns entworfene Merkmale, etwa Frequenzanteile. Sie sind eine ernstzunehmende Vergleichsgröße.

1. **Neue Anwendung mit wenigen Beispielen.** Eine lineare Regression mit quadratischer Regularisierung und zentrierten Daten erhält drei Stützbeispiele pro Zielklasse. Die Klassenentscheidung folgt dem höchsten Score. Drei Fächer mit je 192 Prüfbeispielen.
2. **Ähnlichkeit.** Zu jedem Prüffall die nächste andere Beobachtung desselben Prüfbestands im euklidischen Abstand suchen. Erst danach wird die Zugehörigkeit zur gleichen Klasse geprüft. Diese Suche verwendet die übrigen unbeschrifteten Prüfeingaben. Sie kann von derselben Person und Aufnahme profitieren. Die zusätzliche Prüfung bei Bewegungen schließt dieselbe Person aus.
3. **Sensorwechsel.** Eine weitere Regression verbindet die Darstellungen von Rumpf und rechtem Bein. Pro Klasse werden drei Stützfälle in der Reihenfolge des Bestands gepaart. Die Aufnahmen sind zeitversetzt. Die Zielklasse folgt aus dem nächstgelegenen Klassenmittel des anderen Sensors. Beide Richtungen werden getrennt gespeichert. Das erste Feld der Liste ist für Bilder ohne zweiten Sensor reserviert und zählt nicht zum Nenner.

Die Hauptprobe nutzt die ersten drei Beispiele jeder Klasse. Bei Bewegung stammen diese aus einer der beiden verfügbaren Entwicklungspersonen. Die [nachträgliche Prüfung](../scripts/locate11ao.py) zieht acht andere Stützmengen aus beiden Personen. Sämtliche Verfahren sehen pro Wiederholung dieselben Stützfälle. Diese Wiederholungen verändern den Leser und seine Beispiele, nicht die Zahl unabhängiger Prüffälle.

## Ein längerer Block mit größerer Wahlfreiheit

Der [Schüler](../src/vibeweights/inquiry11ao.py) beginnt mit denselben Grundgewichten und je 96 bestätigten Beobachtungen wie PT11AN. Die drei Fachbereiche mit je 32 aktiven Zeilen bleiben über alle 288 Entscheidungen stabil. Der Schüler sieht alle 48 Entscheidungen 48 weitere unbeschriftete Angebote pro Fach. Er darf auf frühere Angebote zurückkommen. Er kann die gleiche Fähigkeit mehrfach hintereinander üben und selbst im Folgeunterricht bei ihr bleiben. Es gibt keine verpflichtende Zahl von Fragen, Fachwechseln, Neuerfindungen oder Gegenproben.

**Grenzen dieser Freiheit.** Wir bestimmen weiterhin den Datenraum, drei Fächer, die Klassenziele, das Lernverfahren, die Messgrößen, die Eingangsaufbereitung und das Budget. Der Schüler wählt in jedem Durchgang eine Übung und eine Fortsetzung. Ein freies Gespräch, eine eigenständige Wahl neuer Wahrnehmungskanäle oder ein selbst erfundenes langfristiges Bildungsziel wären weitergehende Fähigkeiten. Die Versuche sind lokale neuronale Lernmodelle innerhalb des Projekts.

**Entscheidung und Rückmeldung.** Ein reguliertes lineares Modell schätzt auf Basis von 16 Merkmalen den Handlungsertrag und die erwartete Änderung von drei Größen. Diese sind die Kreuzentropie, die Fehlerquote und der Anteil falscher Antworten mit mindestens 90 % angegebener Sicherheit. Es kennt unter anderem den gemessenen Verlust pro Fach, dessen Abstand zum Mittel, die Zeit seit der letzten Wahl, die Entwicklung der Fehler und die Abweichung früherer Prognosen. Die Zeit geht als Anteil der verstrichenen Entscheidungen an dieser Zahl plus zwölf ein. Die vier Ausgänge werden aus dem bisherigen Verlauf aktualisiert. Der nächste Schritt nutzt den erwarteten Ertrag, eine Prämie für unsichere Vorhersagen und Zufall. Die Fortsetzung verwendet das Fach der zweitplatzierten Handlung. Diese kann zum gleichen Fach gehören. Die Auswahl erhält die Fortschrittsmessung, die eigentliche Rückmeldung folgt erst nach der Wahl.

**Eine Übungsform verändern.** Der neue Erzeuger ist eine kleine veränderliche nichtlineare Funktion. Für jede Eingabekoordinate erhält er den Wert des eigenen und eines zweiten bestätigten Beispiels derselben Klasse sowie den Vorhersagefehler des ersten. Er berechnet für diese Koordinate eine Abweichung bis 0,35 in standardisierten Einheiten. Die Verarbeitung erhält gemeinsam unbesetzte Koordinaten bei null. Kandidaten verändern Gewichte, ergänzen eine versteckte Einheit oder entfernen eine von mehreren Einheiten. Ein fester Katalog von acht auswählbaren Bearbeitungsschritten wie in PT11AN ist hier entfallen. Die Funktionsfamilie und die Regel für Kandidaten bleiben vorgegeben. Selbst erzeugte Werte verändern niemals den Bestand bestätigter Belege.

**Was ein Gegenversuch kostet.** Pro Durchgang stehen zwölf Einheiten zur Verfügung. Vier zusätzliche Antworten kosten vier Einheiten. Jede Aktualisierung kostet eine Einheit, auch auf einer Vergleichskopie. Zwei Schritte Folgeunterricht pro Pfad nutzen denselben zuvor bestätigten Bestand und dieselben Zufallsziehungen. Die restlichen Schritte gehen an den gewählten Eingriff und gegebenenfalls seine Alternative.

| Wahl | Unterschied zwischen tatsächlicher und verglichener Handlung |
| --- | --- |
| Auslassen | Die Kopie erhält nur den identischen Folgeunterricht. |
| Frage | Der Schüler verwendet vier neue Antworten im ersten Übungsschritt. Die Kopie behält die vorherigen Beispiele. |
| Erzeuger | Beide Seiten sehen die gleichen Belege. Der Schüler prüft eine Änderung des Erzeugers gegen den bisherigen Stand. |

Die Wahl zwischen diesen Prüfungen hängt von früheren Prognoseabweichungen, Unsicherheit und den kompatiblen Handlungen ab. Gemessen wird jeweils vor dem Eingriff, danach und nach dem gleichen Folgeunterricht. Ohne Kopie zählt die Verbesserung des tatsächlichen Schülers seit Beginn. Mit Kopie zählt der Vorteil gegenüber der Alternative nach dem Folgeunterricht. Der Ertrag wird mit dem Faktor 20 und dem Tangens hyperbolicus skaliert. Das Hauptverfahren verwendet die mittlere Verlustsenkung, die Variante zur Trefferrückmeldung die Senkung der Fehlerquote. Bei positivem Vergleich des Erzeugers bleibt die geänderte Funktion für spätere Übungen erhalten. Die bereits erlebte Übung wirkt in beiden Fällen auf den Schüler weiter. Ablehnung einer Variante widerruft also nicht den erlebten Lernschritt.

Die Prüfung durch Auslassen gibt der Kopie weniger Aktualisierungen. Der Vergleich zur Frage misst den kurzfristigen Gebrauch der neuen Antworten, nicht ihren gesamten künftigen Wert. Die Gegenproben betreffen vom Schüler selbst ausgewählte Situationen. Das Verfahren ohne Kopien verändert auch die verfügbaren Handlungen, Aktualisierungszahlen und zukünftigen Erfahrungen. Ein Unterschied zwischen den Kursen lässt sich deshalb nicht allein der Fähigkeit zur Selbstkritik zuschreiben.

**Feste Vergleiche und Kosten.** Der zyklische Kurs wechselt das Hauptfach und fragt in jedem zweiten Durchgang vier zufällige verfügbare Fälle ab. Die schwächste Fähigkeit wird im zweiten Vergleich nach dem aktuellen Verlust gewählt. Fragen betreffen dort unsichere und unterschiedliche Beobachtungen. Bei beiden folgt das nächste Fach. Ist das Angebot ausgeschöpft, wird das verbleibende Budget für Wiederholung verwendet. Beide üben auf bestätigten Eingaben ohne veränderlichen Erzeuger. Verglichen wird nach der Grundausbildung das gleiche Budget. Auswahl, Auswertung, Datenbeschaffung, spätere Diagnose und vorgelagerte Ausbildung haben zusätzliche Rechenkosten. Die Einheiten sind keine Laufzeitmessungen.

## Wo liegt ein nutzbarer Fortschritt?

**Austausch von Schichten.** Auf derselben Schlussbelegung werden der Eingangsbereich einschließlich der verborgenen Verschiebung und die Ausgabegewichte jeweils vom Anfang oder Ende genommen. Es erfolgt keine Aktualisierung dieser Kombinationen. Ein Wechsel kann die Abstimmung zwischen beiden Schichten stören. Die Messung belegt Verwendbarkeit einer Kombination. Sie lokalisiert keine einzelnen Fakten.

**Sicherheit der Antworten.** Die nachträgliche [Kalibrierung](../scripts/calibrate11ao.py) wählt je Fach und Zeitpunkt auf dem bereits zur Beobachtung genutzten Entwicklungsbestand einen positiven Temperaturwert aus 81 logarithmisch verteilten Werten zwischen 0,25 und 8. Alle Prüfentscheidungen müssen unverändert bleiben. Die Kreuzentropie reagiert stark auf sehr sichere Irrtümer. Ergänzend wird die Summe der quadratischen Abweichungen aller Klassenwahrscheinlichkeiten von der richtigen Verteilung gemittelt. Die Prüfung misst die Empfindlichkeit gegenüber der Angabe von Sicherheit. Sie fließt nicht ins Lernen ein.

**Kreuzversuch.** [Vier Schüler und vier Methoden](../scripts/cross11ao.py) werden vollständig kombiniert. Vom Schüler stammen ausschließlich die Eingangsgewichte und Verschiebungen der verborgenen Einheiten, wahlweise nach der Grundausbildung oder nach dem Erfahrungsblock. Die Methode gibt die beiden Regressionsstatistiken und die Gewichte des erlernten Übungserzeugers weiter. Die Herkunft der Methode kann dieselbe wie die des Schülers sein. Zusätzlich gibt es die adaptive Methode ohne übertragene Erfahrung und zyklischen Unterricht. Pro Zufallsfolge werden neue, identische Ausgabegewichte und frische Optimierer verwendet. Die Schüler erhalten eine gemeinsame Grundausbildung von 96 Schritten auf dem Zielbestand und anschließend 72 Entscheidungen mit je zwölf Einheiten. Sie dürfen sich weiterentwickeln. Zwei Zufallsfolgen ergeben 96 Verläufe.

Primär zählt die mittlere Kreuzentropie auf drei unabhängigen Fachpausen von jeweils 24 weiteren Schritten auf den beiden übrigen Gebieten. Für die isolierte Wirkung des Schülerzustands halten wir die neue, unerfahrene Strategie konstant. Für die isolierte Wirkung der mitgebrachten Methode halten wir die Gewichte der Grundausbildung konstant. Für die gemeinsame Wirkung werden die vier Methoden gleich gewichtet. Die Wechselwirkung ist die gemeinsame Verbesserung abzüglich beider Einzeleffekte. Das ist keine eindeutige Aufteilung der Ursachen des Lernens.

Eine beschreibende Zerlegung der 16 Zellmittel trennt Abweichungen nach Schülerherkunft, Methodenherkunft und deren Kombination. Sie schätzt keine angeborenen Eigenschaften und keine allgemeingültigen Erklärungsanteile. Die Variation zwischen den beiden Wiederholungen wird separat ausgewiesen. Diese sind gepaart und verwenden dieselben Prüffälle.

**Zusatzlauf nach der Sichtung.** [Vier weitere Ausgangszustände](../scripts/repeat11ao.py) und zwei neue gemeinsame Zufallsfolgen erhalten die vier unveränderten Methoden. Die 96 Kombinationen werden um 16 Kontrollen mit einem ebenso langen, aber zyklischen Quellunterricht ergänzt. Ausbildung und Prüfbeispiele bleiben dieselben. Hierdurch wächst die Zahl der Initialisierungen, nicht die Zahl der Datensätze.

## Material und Grenzen

Die [Aufbereitung](../scripts/material11ao.py) verwendet die [Quellen und Prüfsummen von PT11AN](COURSE11AN.md). Bilder aus [Fashion-MNIST](https://github.com/zalandoresearch/fashion-mnist) von Xiao, Rasul und Vollgraf, Bewegungssignale aus [Daily and Sports Activities](https://doi.org/10.24432/C5C59F) von Barshan und Altun, UCI, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Die neuen Bildinhalte sind per SHA-256 von PT11AL, AM und beiden AN-Beständen getrennt. Zeitabschnitte 25–36 am linken Arm und 41–52 am linken Bein waren dort in PT11AN nicht als Eingabe genutzt. Sie können zeitlich mit anderen Sensoren früherer Versuche zusammenfallen. Es sind dieselben Aufnahmepersonen.

Je Fach 96 bestätigte Anfangsbelege, 288 zusätzliche Angebote und 144 neue Prüffälle. Die 48 Fortschrittsbeispiele und 96 Rückmeldefälle bleiben vom früheren Bestand erhalten. Bei Bewegung stammen Lernfälle von Personen 1–4, Entwicklungsfälle von 5 und 6, Prüffälle von 7 und 8. Die zweite Aufgabe verwendet den Zielbestand von PT11AN. Bei den Bildern sind alle Inhalte neu für den jeweiligen Quellschüler. Vier der sechs Zielklassen sind anders, die Klassen 1 und 5 kommen in beiden Bildvokabularen vor. Die sechs Zieltätigkeiten sind andere. Diese Prüfungen sind für die jeweilige Quellausbildung zurückgehalten. Der Forschungsgruppe ist der Datensatz bekannt. Die verschiedenen Lesertests und Kreuzversuche auf demselben Bestand sind keine unabhängigen Bestätigungen.

## Schutz und Nachweis

Der [Versuchsleiter](../scripts/inquiry11ao.py) rekonstruiert die geschützten Textlinien und vergleicht Antworten, Herkunft, Kern, seltene und abhängige Wege. Drei Neustarts müssen alle späteren Entscheidungen und Zustände reproduzieren. Nach Entfernung der ersten neu gekauften Beobachtung wird der gesamte Verlauf neu gelernt. Die zusätzliche Veränderung der entfernten Eingabe und Antwort darf am Neuaufbau nichts ändern. Der Widerruf erfordert Neulernen.

[Private Spezialisten](../src/vibeweights/specialist11ao.py) erzeugen pro Fach bis zu 24 Korrekturen in der Umgebung aktueller Fehler. Eine getrennte Kopie übt 48 Schritte je Fach mit den korrigierten Ausgaben und doppelter Gewichtung der schon richtigen Fälle. Nur bei mehr richtigen Entwicklungsfällen insgesamt ohne Rückgang in einem Fach besteht die Vorprüfung. Ein trotz Ablehnung gerechneter Verdichtungsversuch ist als hypothetisch markiert. Als empfindliche alte Treffer zählen richtige Antworten mit höchstens 0,10 Abstand der beiden höchsten Klassenwahrscheinlichkeiten. Das ist eine enge Ersatzgröße für gefährdete Fälle. Jede Kopie wird verworfen und die Identität des Originals geprüft.

## Reproduktion

Die [Testumgebung](../.github/workflows/pt11ao-check.yml) legt Python, Pakete, numerische Einstellungen und FFmpeg für die vollständige Reihe fest. Für die neuen Tests und den Vergleich der archivierten Messungen mit der Zusammenfassung im Projektverzeichnis ausführen.

```bash
export PYTHONPATH=src:scripts
python -m unittest discover -s tests -p 'test_*11ao.py'
python tests/audit11ao.py
```

Die drei Wahrheitswerte der Nachrechnung bezeichnen der Reihe nach Fortschritt bei neuen Klassen in PT11AN, Sieg über beide festen Unterrichtsfolgen in PT11AO und Sieg über die Variante ohne Gegenversuche. Ein negatives Forschungsergebnis kann korrekt reproduziert sein.

Für eine neue Erhebung die vier Aufträge je Arbeitsablauf ausführen. [Rückblick](../.github/workflows/pt11ao-past.yml), [Kurs](../.github/workflows/pt11ao-course.yml), [Schichten](../.github/workflows/pt11ao-locate.yml) und [Kalibrierung](../.github/workflows/pt11ao-cal.yml) rekonstruieren die benötigten Verläufe. [Kreuzversuch](../.github/workflows/pt11ao-cross.yml) und [Zusatzlauf](../.github/workflows/pt11ao-repeat.yml) verwenden die vier archivierten Methoden des Kurses. Bei verändertem Kurs diese vorab im getrennten Arbeitsstand ersetzen.

Alle 24 vollständigen Auftragsprotokolle als je eine Textdatei mit Endung `.txt` unter `logs/` ablegen. Keine zusätzlichen Testprotokolle oder doppelten Versuche aufnehmen. Das Zielverzeichnis darf noch nicht existieren.

```bash
python scripts/collect11ao.py logs replay
for f in replay/*.json; do cmp "$f" "docs/evidence/pt11/inquiry11ao/${f##*/}" || exit 1; done
```

Der Sammler erstellt die Einzeldateien ohne `summary.json`. Nur zur Neuberechnung der Zusammenfassung in einer separaten Arbeitskopie liest `python tests/audit11ao.py --write` die Einzeldateien aus `docs/evidence/pt11/inquiry11ao/` und schreibt dort die Zusammenfassung.
