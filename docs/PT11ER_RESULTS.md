# PT11ER · Unterbrochener Unterricht und Quellenwechsel

[Plan](PT11ER_PLAN.md) · [Kurs](../src/vibeweights/durable11er.py) · [Versuch](../scripts/durable11er.py) · [Tests](../tests/test_durable11er.py)

**Nach dem Wechsel einer Quelle benötigten beide bekannten EK-Gruppen je sieben weitere Buchungen.** Der durchgehende Kontrollunterricht benötigt zehn. Bei unveränderten Lehrinhalten stimmten EK-Protokoll ohne Quellenkennungen, Kontextleser, aktive Rollenmatrizen und alle untersuchten EL-Antworten überein. Revisionsnummern, Herkunft und Historien der beiden Wege unterscheiden sich absichtlich.

| Gruppe | Volle EK-Bits hin / zurück | Zusätzliche EK-Bits hin / zurück | Korrekt / offen / falsch | EL-Kopfaufrufe | Arbeitskopie in Byte |
|---|---:|---:|---:|---:|---:|
| A · ek | 54 / 16 | 45 / 13 | 14 / 139 / 0 | 18 | 5.655 |
| B · next | 54 / 18 | 45 / 15 | 8 / 145 / 0 | 12 | 5.723 |

Die neun Starttexte und 36 Angebote jeder Gruppe waren schon in EK bekannt. Beide Lehrer nutzten dieselbe lokale Inhaltsvorgabe. EK wählte sechs Fragen mit Bestätigung und ohne Spender. EO wählte vier Rollen nach Bedarf. Der Kontrolllauf ruft Inquiry und Workshop.lesson direkt auf. Den zweiten EK-Auftrag des dauerhaften Laufs beantwortete ein neu gestarteter Interpreter. Die 51 reservierten Kontexte je Gruppe dienten anschließend mit je drei Codewörtern als Funktionsprüfung von Council.ask. Für bekannte Zielrollen stand die richtige Alternative neben einer anderen zur Wahl. Die vielen Enthaltungen umfassen sowohl ungelöste als auch bewusst offene Fälle. Dies misst Wiederaufnahme bei kleinem Unterrichtsbudget. Eine Aussage über freie Sprache oder die Güte der Lehrer lässt sich daraus nicht ableiten.

Anna und Ben wechselten zunächst nach jeder Antwort. Nach dem Wechsel von Bens Version 1 auf 2 blieben Annas erste EK-Antwort und zwei direkt bestätigte Zuordnungen von Welt und Codewort erhalten. Alle EK-Antworten ab Bens erster Antwort verfielen wegen der adaptiven Auswahl, auch die späteren Beiträge von Anna. Ben beantwortete anschließend fünf EK- und zwei Rollenfragen. Damit standen bei Revision 35 pro Gruppe insgesamt fünf Buchungen von Anna und zwölf von Ben im Journal. Vollständiger Neuunterricht hätte weitere zehn statt sieben Antworten verlangt. Die Bits erfassen die EK-Felder gemäß Inquiry.cost. Rollen, Schlüssel, Transport, Reservierungen und CPU-Zeit sind darin nicht enthalten. Die SQLite-Datei belegte je 16.384 Byte. Vollständige Rekonstruktion bei jedem Zugriff kostet zusätzliche Arbeit und wurde nur in diesen kurzen Folgen untersucht.

## Entscheidung und Grenzen

Course verlangt einen vom Host getrennt gehaltenen, vertrauenswürdigen SQLite-Pfad außerhalb des rücksetzbaren Arbeitsverzeichnisses. Nur das Journal entscheidet. Die Arbeitskopie enthält die Ereignisse, die offene Frage und den gepackten Verbund. Sie kann vor Commit einen Kandidaten enthalten und darf nie direkt als aktuelle Freigabe dienen. Bei jedem Zugriff rekonstruiert der Kurs unter BEGIN IMMEDIATE den Verlauf, prüft HMACs, Auftragsbasis und Revisionskette und ersetzt eine abweichende Kopie. Nur ein erfolgreicher Commit macht eine Antwort samt Buchung verbindlich. Ein früher abgerufener Snapshot bleibt historisch. Für aktuelle Ergebnisse ist read() erneut aufzurufen.

Die Auftragsbasis bindet Sitzung, Startmaterial, Angebot, Begriffe, Codewörter, Geltungsbereich, Budget und Lehrerschlüssel. Jede Signatur bindet zusätzlich die konkrete Frage, ihre Vorgeschichte und die Quellenversion. Die Schlüssel im Versuch sind öffentliches Testmaterial. Der vertrauenswürdige Host vergibt eindeutige Sitzungskennungen, entscheidet über Quellenversionen und benennt bei einem simulierten Ausfall den Ersatzlehrer. redirect entzieht nur den offenen Auftrag. replace_source erhöht die Generation, entzieht die alte Lehre und verwirft auch eine offene Frage. Bereits geleistete Zahlungen im Sinne lokaler Buchungen bleiben gezählt. Der Test eines geänderten Rollenurteils ersetzt die alte Rolle durch eine andere. Nur die exakte Wiederholung der letzten verbuchten Nachricht bestätigt sich ohne erneute Wirkung.

Je ein Prozess endete nach Schreiben der vorläufigen Arbeitskopie innerhalb der Transaktion und unmittelbar nach dem Commit. Die sechs Übergänge waren EK-Anforderung, Neuvergabe, EK-Antwort, EO-Anforderung, EO-Antwort und Versionswechsel. Alle zwölf harten Abbrüche lieferten den erwarteten vollständigen alten oder neuen Stand. Eine vollständige Rücksetzung des Arbeitsverzeichnisses auf die offene zweite EK-Frage nach Versionswechsel wurde in beiden Gruppen erkannt und repariert. Vier gleichzeitige identische Antworten über getrennte SQLite-Verbindungen ergaben eine Buchung und drei Wiederholungen. Zwei unterschiedliche Antworten ergaben eine Buchung und eine Ablehnung.

Die zweite Datei simuliert eine unabhängige Aktualitätsquelle auf derselben Maschine. Wer beide Speicher oder die vertrauenswürdige Konfiguration zurücksetzt, kann diese Garantie aufheben. Ohne Journal verweigert der Kurs den Zugriff. Keine Prüfung von Stromverlust, Ersteinrichtung unter Abbruch, Dateisystemschäden oder externer Abrechnung. Die Ausfallentscheidung ist manuell simuliert. Kein ED3-Import im ER-Versuch, kein Netzwerk, keine Aktivierung in Studio.

## Gegenprüfung und Nachbesserung

Die unabhängige Gegenprüfung fand vor der Übergabe drei Fehlerklassen. Fünf neue Regressionstests am ersten Entwurf meldeten sieben fehlgeschlagene Prüfungen und einen unerwarteten Typfehler. Ein sechster Test prüft den Erhalt fremder Dateien.

- **Umgeleitetes Arbeitsverzeichnis.** Nach Ersetzen des Verzeichnisses durch einen symbolischen Link überschritt die Reparatur dessen Grenze und überschrieb eine fremde Testdatei. Der Kurs prüft jetzt den Pfad einschließlich seiner Eltern beim Aufbau und erneut beim Zugriff. Unter POSIX öffnet er alle Komponenten relativ zum geöffneten Elternverzeichnis mit O_NOFOLLOW. Auch die Umbenennung verwendet das Verzeichnishandle. Verweise und Mehrfachverlinkung an beiden reservierten Dateinamen führen zum Abbruch. Eine vorhandene SQLite-Datei am JSON-Ziel bleibt erhalten, eine fremde temporäre Datei ebenfalls. Das Arbeitsverzeichnis muss weiterhin für diesen Kurs reserviert sein. Andere Plattformen verwenden Pfadprüfungen ohne verankerten Dateideskriptor. Gleichzeitige Pfadänderungen dort sind ungetestet.
- **Unzulässige Eingaben.** Eine einzelne Zeichenkette als Angebot, Wortschatz oder Folge von Codewörtern wurde in Buchstaben zerlegt. Zwei Zeichen konnten als Startzeile durchgehen. Die Eingangsprüfung erfolgt jetzt vor der Umwandlung. Startzeilen müssen Listen oder Tupel sein.
- **Geänderte Auswahl beim Wiederaufbau.** Der simulierte Wechsel von aktiver Wortfrage zu direkter Satzfrage ließ die alte Revisionskennung zunächst unverändert. Nun bindet jeder Übergang auch die offene Frage und die kumulierten EK-Bitkosten. Auswahlwechsel und verdoppelte Kosten bei gleicher Auswahl werden vor jeder Reparatur erkannt. Dies ändert die Prüfsummen gegenüber dem unveröffentlichten Entwurf. Die Antwortzahlen bleiben gleich.

## Wiederholung

```sh
export PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m unittest discover -s tests -p 'test_*11e[klnor].py'
python scripts/durable11er.py
PYTHONHASHSEED=122 python scripts/durable11er.py | sha256sum
```

Lokaler CPU-Teilbestand auf 4ee85848 mit diesen Ergänzungen, Python 3.12.16, NumPy 2.3.5 und SQLite 3.55.0. 47 Tests einschließlich 18 ER-Tests in 7,607 Sekunden bestanden, keine Auslassungen. Zwei vollständige Versuchsläufe mit Hash-Startwerten 1 und 122 in 3,776 und 3,401 Sekunden einschließlich Prozessstarts ergaben einschließlich Zeilenumbruch dieselbe JSON-Prüfsumme `0a81eb5735003c21a54cd96d732416366c31928f08c608b81262322d8c7c2469`. Der erste Zeitmessaufruf scheiterte vor dem Start an einem fehlenden externen time-Programm. Gemessen wurde anschließend mit der Bash-Zeitmessung.
