# PT06S · Korrigieren und widerrufen im deutschen Dialog

**Wofür die Übung gedacht ist.** Zwei vorbereitete Quellen widersprechen sich. Das Programm soll eine Ausnahme für ein einzelnes Paket von einem Partnerwechsel für eine ganze Frageform unterscheiden. Der [Dialog](../scripts/lesson06s.py) erwartet ein Antwortwort und eine ausdrückliche Bestätigung. Er meldet das Ergebnis der Prüfung. Ungeprüfte Antworten gibt er nicht aus.

Der Versuch verwendet einen festen synthetischen Kurs mit vier Frageformen. Bitte nur Übungsdaten eingeben. Die SQLite-Datei enthält unverschlüsselte Texte und auch frühere, bereits widerrufene Inhalte. Ein Widerruf ändert, was für die Beantwortung gilt. Er löscht die frühere Aufzeichnung nicht.

## Start

Im vollständigen Checkout mit den [CPU-Abhängigkeiten](../.github/workflows/pt06s.yml) arbeiten. Ohne Argumente verwendet `python scripts/lesson06s.py` eine temporäre Übung, die bei regulärem Ende gelöscht wird. Für den folgenden Ablauf eine freie Datei wählen.

```sh
python scripts/lesson06s.py --neu kurs.sqlite
```

Der erste Start baut die vorunterrichtete Sitzung auf. `--neu` überschreibt keine vorhandene Datei. Die folgenden Textblöcke enthalten nur die Eingaben, jede Zeile einzeln senden. Das Beispiel beginnt in einer neuen Sitzung.

## 1 · Einen einzelnen Fakt korrigieren

```text
Prüfe Welche Angabe zu Paket Kira in Konrad nennt das Zeichen, wenn die Farbe bekannt ist?
Richtig ist Blitz.
Welche Angabe zu Paket Elina in Edgar nennt das Zeichen, wenn die Farbe bekannt ist?
Richtig ist Quarz.
Nur dieser Fall
Ja
```

Die erste Prüfung besteht. Ereignis 1 legt Quarz nur als Zeichen für Elina in Edgar fest. Die Farbe desselben Pakets und die Zeichen anderer Pakete bleiben unberührt. Die Eingabe „Prüfe“ vor einer Frage aktiviert eine reine Prüfung. Die anschließend genannte Antwort dient dort nur als Vergleich.

## 2 · Den Partner für die ganze Frageform ändern

```text
Welche Angabe zu Paket Greta in Gunnar nennt das Zeichen, wenn die Farbe bekannt ist?
Richtig ist Schirm.
Ganze Frageform
Welche Angabe zu Paket Hugo in Helene nennt das Zeichen, wenn die Farbe bekannt ist?
Richtig ist Brücke.
Ja
Prüfe Welche Angabe zu Paket Kira in Konrad nennt das Zeichen, wenn die Farbe bekannt ist?
Richtig ist Flügel.
Prüfe Welche Angabe zu Paket Elina in Edgar nennt das Zeichen, wenn die Farbe bekannt ist?
Richtig ist Quarz.
Ende
```

Das System bewertet zwei getrennt vorgegebene Kontrollfragen sowie die beiden Lehrbeispiele. Nur die Lehrbeispiele ändern die Einladungsgewichte. Ereignis 2 schaltet den Partner für diese Frageform um. Kira erhält jetzt Flügel. Die Ausnahme Quarz gilt weiter. Beide Prüfungen bestehen.

## 3 · Neu öffnen und nur den Wechsel widerrufen

```sh
python scripts/lesson06s.py --weiter kurs.sqlite
```

```text
Stand
Widerrufe 2
Ja
Prüfe Welche Angabe zu Paket Kira in Konrad nennt das Zeichen, wenn die Farbe bekannt ist?
Richtig ist Blitz.
Prüfe Welche Angabe zu Paket Elina in Edgar nennt das Zeichen, wenn die Farbe bekannt ist?
Richtig ist Quarz.
Ende
```

Der Partner für Zeichen ist wieder der ursprüngliche. Die spätere Prüfung von Quarz zeigt, dass die Ausnahme erhalten blieb. Beide Prüfungen bestehen. Für die nächste Sitzung erneut `--weiter kurs.sqlite` verwenden.

## 4 · Auch die Ausnahme zurücknehmen

```text
Widerrufe 1
Ja
Prüfe Welche Angabe zu Paket Elina in Edgar nennt das Zeichen, wenn die Farbe bekannt ist?
Richtig ist Sonne.
Stand
Ende
```

Nun gilt wieder Sonne. Eine abgebrochene Vorschau wird beim Öffnen nicht fortgesetzt. „Nein“ und „Abbruch“ verwerfen den offenen Schritt. „Stand“ verwirft ebenfalls eine offene Vorschau und zeigt die noch nicht widerrufenen Korrekturen. Bei mehrfacher Korrektur derselben Adresse zählt der jüngste noch gültige Eintrag. Der [Prozesstest](../tests/test_lesson06s.py) prüft den Ablauf mit drei Starts, einschließlich eines offenen Widerrufs beim Beenden und des Überschreibschutzes.

## Was die Übung absichtlich begrenzt

Die festgelegten Kontrollantworten stützen hier einen Wechsel bei Zeichen und Spielzeug. Bei Farbe und Futter bestätigen sie den bisherigen Partner. Diese Werte liefert die Versuchsumgebung. Die unterrichtende Person kann sie im laufenden Dialog nicht festlegen. Pro Frageform stehen zwei Kontrollfälle für einen bestätigten Wechsel bereit. Ein Widerruf gibt sie nicht erneut frei. Für weitere Wechsel braucht die Umgebung weitere vorab festgelegte Kontrollfälle. Bei fehlender Bestätigung bleibt die bisherige Auswahl erhalten.

Die Übung dient der Erforschung der Zusammenarbeit. Für das Erlernen neuer Wortlaute gibt es daneben die [PT06N-Übung](PT06N_INQUIRY.md). [Versuchsbericht und Grenzen](PT06S_RESULTS.md).
