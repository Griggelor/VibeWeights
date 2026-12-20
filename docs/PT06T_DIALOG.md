# Eine neue Frageform unterrichten und eine Ausnahme zurücknehmen

[Messung](PT06T_RESULTS.md) · [Kommandozeile](../scripts/lesson06t.py) · [Unterrichtslogik](../src/vibeweights/transfer06t.py) · [Standkennung](../src/vibeweights/retention07.py)

Der Dialog ist eine lokale Entwicklungsübung mit dem [älteren PT06S-Kurs](evidence/pt06s/courses06s.json). Er prüft Antworten im Gespräch gegen ein von der Lehrperson genanntes Wort. Er gibt keine unbestätigten Vorschläge als Lösung aus. Das SQLite-Journal enthält Eingaben und Belege im Klartext. Bitte nur synthetische Übungsdaten verwenden. Das Journal ist für eine schreibende Anwendung ausgelegt.

## Start

In der eingerichteten VibeWeights-Entwicklungsumgebung vom Projektverzeichnis aus starten. Ohne Argumente ist die Sitzung temporär. Die erste Zeile erzeugt eine neue Datei und verweigert das Überschreiben. Bei einem späteren Start verwendet die zweite Zeile eine bereits vorhandene PT06T-Sitzung.

```sh
python scripts/lesson06t.py --neu uebung.sqlite
python scripts/lesson06t.py --weiter uebung.sqlite
```

## Ein vollständiges Beispiel

In einer neuen Sitzung jede Zeile als eigene Eingabe senden. Die beiden bekannten Antworten zu Ada und Benno dienen als Belege für eine neue Frageform. Die Übung kennt außerdem die ursprüngliche Antwort zu Elina. Nur für diese Adresse folgt eine Ausnahme.

```text
Beobachtung mit Antwort Stern: Wie lautet die Kennung von Ada im Gebiet Albrecht?
Beobachtung mit Antwort Welle: Wie lautet die Kennung von Benno im Gebiet Britta?
Ja
Wie lautet die Kennung von Elina im Gebiet Edgar?
Richtig ist Baum.
Nur dieser Fall
Ja
Stand
Ende
```

Nach dem erneuten Öffnen lässt sich die Ausnahme über beide Formulierungen prüfen. Ereignis 1 ist in diesem Beispiel die Frageform, Ereignis 2 die lokale Korrektur. Mit anderen Eingaben können die Nummern abweichen. Vor einem Widerruf die Vorschau prüfen.

```text
Prüfe Welche Angabe zu Paket Elina in Edgar nennt das Zeichen, wenn die Farbe bekannt ist?
Richtig ist Baum.
Prüfe Wie lautet die Kennung von Elina im Gebiet Edgar?
Richtig ist Baum.
Widerrufe 1
Ja
Stand
Ende
```

Nach einem weiteren Neustart fragt die neue Formulierung wieder nach Belegen. Die ursprüngliche Frage erreicht weiterhin die Ausnahme. Nach Widerruf von Ereignis 2 gilt der frühere Wert Sonne.

```text
Wie lautet die Kennung von Elina im Gebiet Edgar?
Prüfe Welche Angabe zu Paket Elina in Edgar nennt das Zeichen, wenn die Farbe bekannt ist?
Richtig ist Baum.
Widerrufe 2
Ja
Prüfe Welche Angabe zu Paket Elina in Edgar nennt das Zeichen, wenn die Farbe bekannt ist?
Richtig ist Sonne.
Stand
Ende
```

## Weitere Versuche

Zwei verschiedene Wortfolgen können nach je einer zusätzlichen Beobachtung gemeinsam bestätigt werden. In einer frischen Sitzung mit folgendem Unterricht beginnen.

```text
Beobachtung mit Antwort Stern: Wie lautet die Kennung von Ada im Gebiet Albrecht?
Beobachtung mit Antwort Welle: In Britta, welches Merkmal verzeichnet man für Benno?
Beobachtung mit Antwort Raute: Wie lautet die Kennung von Clara im Gebiet Cosima?
Beobachtung mit Antwort Segel: In Dora, welches Merkmal verzeichnet man für David?
Ja
Stand
```

Die beiden Ereignisnummern folgen der sortierten Grammatik. Mit „Stand“ lässt sich die Zuordnung vor dem Widerruf nachlesen. Für eine allgemeine Korrektur verlangt „Ganze Frageform“ zwei unterschiedliche Adressen derselben Bedeutung. Die vorbereitete Übung prüft zuerst die unabhängigen Belege. Eine Umstellung betrifft alle Formulierungen, die denselben ursprünglichen Leser und dieselbe Sensorposition erreichen. „Abbruch“, „Nein“, „Stand“ und das Schließen verwerfen unbestätigte Schritte.

## Einen bekannten Widerruf beim Laden verlangen

„Stand“ druckt die Standkennung aus. Die aktuelle Kennung nach einer wichtigen Änderung separat aufbewahren. Mit `--weiter uebung.sqlite --mindestens KENNUNG` wird nur ein Verlauf geöffnet, der den gewünschten Eintrag nachweislich enthält. Dabei KENNUNG durch die gesamte ausgegebene Folge aus Nummer, Punkt und Prüfsumme ersetzen. Spätere Änderungen auf demselben Verlauf bleiben zulässig. Eine Abzweigung mit gleich vielen, aber anderen Einträgen genügt nicht.

Eine alte, in sich stimmige Sicherung kann ohne eine separat bekannte neuere Kennung unerkannt bleiben. Die Kennung schützt vor versehentlich falschen Ständen. Sie ersetzt weder Authentifizierung noch ein extern gesichertes Journal. Sie stellt auch keine fehlenden Ereignisse wieder her.
