# PT11EX · Gemeinsame Wiederaufnahme des Verbunds

[Plan](PT11EX_PLAN.md) · [Register](../src/vibeweights/registry11ex.py) · [ER](../src/vibeweights/durable11er.py) · [Versuch](../scripts/registry11ex.py) · [Tests](../tests/test_registry11ex.py)

**Ergebnis.** In beiden Rollenbelegungen entzog der Wechsel eines gemeinsamen Vorfahren genau zwei von vier Spezialisierungen. Die übrigen beantworteten alle zwölf zugehörigen Anfragen richtig. Beide zurückgespielten Arbeitskopien wurden repariert. Der vollständige Verlauf wird mit jeder Korrektur teurer. Für häufige Lesezugriffe sollte als Nächstes eine unabhängig überprüfbare Zwischenablage des letzten gültigen Stands gegen diesen Referenzpfad geprüft werden.

## Zuständigkeit und Einsatzgrenze

`Registry` ist ein optionaler ER-Kurs mit eigenem Sitzungsformat. Der bestehende `Course` behält seine bisherige Wiederholungsklasse. Eine neue Sitzung mit eigenem vertrauenswürdigem SQLite-Pfad und reserviertem Arbeitsverzeichnis anlegen. Keine Umwandlung alter Sitzungen. EK, EO und Belegänderungen laufen durch dieselbe Transaktion mit `BEGIN IMMEDIATE`. Vor dem Commit bleibt die Arbeitskopie unverbindlich. Sie enthält Ereignisse und den Elternrat. Für aktuelle Antworten stets `read().branch.ask` verwenden. Der bloße Rat enthält die erweiterten Sperren nicht.

Der vertrauenswürdige lokale Host wählt mit `select(revision, pin, replaces=...)` genau einen vollständigen EQ3-Beleg. Die Auswahl bindet die vorige Kettenspitze einschließlich Quellenständen, Elternkennung, Revision und gegebenenfalls zurückzunehmendem Beleg. Sie schließt parallele Lehreraufträge aus. `admit` prüft die Lieferung und rekonstruiert den ganzen EU-Verbund. Eine misslungene Korrektur erhält den bisherigen Verbund samt Auswahl. `cancel` verwirft nur die Auswahl. `withdraw` entfernt einen Beitrag. Entzogene Dateikennungen bleiben in derselben Sitzung gesperrt, auch nach Rückkehr des ursprünglichen Elterninhalts. Für eine fachliche Neuzulassung wird ein neuer Beleg benötigt. Die EX-Operationen buchen keine ER-Lehrerantworten.

Ein geänderter Elternrat entzieht alle Beiträge. Eine einzelne positive EK-Szene ohne neuen bestätigten Anker beließ den Rat auf Elternrevision 4 bei Journalrevision 8. Eine abgelehnte Szene änderte dagegen den Rat und entzog den Beitrag. Der erste Testentwurf erwartete in beiden Fällen eine Änderung. Ein weiterer Test erwartete bei geändertem Herkunftsplan eine späte Kettenprüfung. Tatsächlich scheiterte schon die erste historische signierte Antwort am abweichenden Auftrag. Beide Pfade sind jetzt getrennt geprüft.

Die ES-Prüfung verlangt innerhalb eines Belegs disjunkte Vorfahren aller unterschiedlichen Lehr- und Prüfquellen. Verschiedene Themen dürfen Quellen teilen. Sie stimmen nicht gemeinsam über dieselbe Rolle ab. `replace_source` erhöht auch die Generation aller betroffenen Lehrer, schließt offene Vorgänge und entzieht jeden Beitrag mit der Quelle im eigenen Herkunftspfad. Eine offene Auswahl verfällt. Da das Register vor der Lieferung nur die Kennung kennt, kann der Host die Datei auf der neuen Revision ausdrücklich neu auswählen. Gleiche Spezialisierungen unter anderem Namen scheiterten bei EU. Gemeinsame Vorfahren zweier Lehrer oder eines Lehrers und eines Prüfers wurden abgewiesen. Die absichtlich verschwiegene Kante ließ denselben abhängigen Beleg wieder zu. Das Register vertraut der aktuellen Hostfreigabe und den deklarierten Kanten. EQ3-Dateien selbst beweisen weder Aktualität noch tatsächliche Herkunft. Ein anderer Inhalt mit neuer Freigabe wird neu geprüft. Das Zurücksetzen der vertrauenswürdigen Datenbank ist außerhalb des Versuchs.

## Gegenprüfung vor der Übergabe

Der erste Entwurf ließ einen später nicht mehr widerrufbaren Verbund zu. Zwei Beiträge für „rad“ und „erz“ gaben jeweils „manager“ zurück. Ein dritter Beleg verlangte bei „rad erz draussen“ die Rolle „assistant“. Die beiden konkurrierenden Köpfe enthielten sich gemeinsam. Die Gesamtprüfung ließ damit Revision 10 zu. Sowohl der Entzug des „erz“-Belegs als auch der Wechsel seiner Quelle epsilon scheiterten anschließend an der bislang verdeckten Falschantwort des verbliebenen Kopfes. Nach Neustart stand epsilon weiter auf Generation 1 und „erz“ lieferte „manager“.

EX prüft bei jeder Aufnahme einschließlich Ersatz den Gesamtverbund und jedes neue Paar auf dem gemeinsamen Elternstand. Bestehende Paare wurden bereits bei der vorherigen Aufnahme geprüft. Der aktuelle Router antwortet nur bei genau einem zuständigen Thema. Ein Paar aus Beleg und fremdem Antwortgeber macht dadurch auch den Fehler sichtbar, den weitere Köpfe durch Enthaltung verdecken. Alle sechs Aufnahmereihenfolgen stoppten vor der problematischen Freigabe. Der anschließende Einzelentzug bzw. Quellenwechsel gelang bei den zuvor betroffenen Reihenfolgen. Mit „manager“ als einzig geänderter Vorgabe waren alle sieben nichtleeren Teilmengen zulässig. Die zusätzliche Paarprüfung gilt nur in EX. Der direkte EU-Aufruf prüft weiterhin die ihm übergebene Menge.

Ein unabhängiger Quellenwechsel sperrte im Erstentwurf auch eine nur vorgemerkte alpha-Datei dauerhaft. Jetzt wird die alte Lieferung abgewiesen, während eine neue Freigabe derselben noch nie zugelassenen Datei möglich bleibt. Die Sperre nach tatsächlichem Entzug vergleicht ausschließlich die exakte Dateikennung. Nach Wechsel von alpha scheiterte die erneute Auswahl derselben Datei. Nach bloßem Umordnen der Prüfzeilen und expliziter neuer Hostfreigabe gelang die Aufnahme. EQ3 enthält keine Quellengeneration. Der Host muss die Aktualität deshalb vor jeder Freigabe selbst prüfen. Die erweiterten 16 EX-Tests reproduzierten vor Korrektur einen Fehlschlag und einen Fehler. Anschließend bestanden alle 16.

## Beobachtungen

Bekannte EQ-Szenen mit beiden Belegungen, je zwei signierte EO-Buchungen und vier vollständige Belege. Nach jeder Aufnahme sowie nach Korrektur und Entzug Vergleich mit EU-Neuaufbau auf der erwarteten Menge einschließlich Sperren. Die erwarteten Einzelantworten prüft zusätzlich der EU-Versuch.

| Zustand, beide Belegungen zusammen | Neue Rollen richtig | Alte Rollen richtig | Entfernte Rollen offen | Erweiterte Sperren wirksam |
|---|---:|---:|---:|---:|
| Vier Beiträge | 24/24 | 4/4 | – | 16/16 |
| Nach Wechsel des Vorfahren | 12/12 | 4/4 | 12/12 | 8/8 |
| Nach zusätzlichem Einzelentzug | 6/6 | 4/4 | 18/18 | 4/4 |

Die Korrektur ersetzte die Sperre für „probe vertagt“ durch „wartezeit vorbei“ in beiden Belegungen. Der abschließende Wechsel der Elternquelle entfernte sämtliche Köpfe bei Revision 17. Zwei konkurrierende Auswahlen erhielten genau einen Zuschlag. Ein eigener Interpreter endete nach Schreiben der vorläufigen Arbeitskopie vor Commit, ein weiterer direkt nach Rückkehr der Aufnahme. Beim erneuten Öffnen war einmal die Auswahl offen, einmal genau ein Beitrag verbindlich. Keine Simulation eines Stromverlusts.

Auf einer Kopie beanspruchten zwei Einzelbelege „ring“ und jeweils ein Fachwort. Die Zusammenführung scheiterte am gemeinsamen Anker. Mit je einer gezielten Wortauskunft pro positiver Trainingszeile und auf das eindeutige Wort angepassten Prüfungen blieben „brennschale“ und „generatorwelle“ in beiden Belegungen nutzbar. „ring“ blieb jeweils offen. Diese Aufteilung benötigt geänderte Evidenz und wurde nicht automatisch übernommen.

## Aufwand und Wiederholung

Ein aktiver Beitrag bei festem Elternstand. Je Korrektur eine Auswahl und eine Aufnahme mit neuem Sperrtext. Ein Warmlauf, anschließend fünf Messungen je Spalte. Millisekunden als Median mit Minimum und Maximum aus dem Lauf mit Hash-Start 7. Der EU-Vergleich erhält die aktuelle Menge und den Elternstand direkt im Speicher. Er prüft keine historische Aktualität. Das Register prüft jedes frühere Ereignis erneut, öffnet SQLite und gleicht die Arbeitskopie ab. Die Größen messen Dateien, keinen RAM-Höchststand.

| Weitere Übergänge | SQLite Byte | Arbeitskopie Byte | Register lesen in ms | EU neu aufbauen in ms |
|---:|---:|---:|---:|---:|
| 8 | 20.480 | 9.088 | 6,716 (6,613–6,997) | 0,933 (0,905–0,939) |
| 32 | 57.344 | 28.372 | 28,156 (22,490–75,887) | 1,014 (0,956–7,203) |
| 128 | 212.992 | 105.560 | 94,077 (71,217–105,109) | 0,931 (0,879–0,974) |

Die aktuellen EU-Eingaben belegten zusammen je 1.378 Byte. Die Messung variiert die Historienlänge bei konstantem aktiven Umfang. Keine Hochrechnung auf große aktive Verbünde, kein externer Dienst, keine Aktivierung in Studio oder im Kern.

```bash
export PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m unittest discover -s tests -p 'test_*11e[rsux].py'
PYTHONHASHSEED=7 python scripts/registry11ex.py | sha256sum
PYTHONHASHSEED=122 python scripts/registry11ex.py | sha256sum
```

Lokaler Teilbestand 120ec81e mit EX, AMD EPYC 9V74, Python 3.12.16, NumPy 2.3.5 und SQLite 3.55.0. 56 Tests in 5,963 Sekunden bestanden, davon 16 EX-Tests. Keine Auslassungen. Zwei Prozesse in 7,088 und 8,179 Sekunden lieferten bytegleiches JSON einschließlich Zeilenumbruch mit SHA-256 `314840311adbfc2bdcb7e0b01dca0be141b7a69c10f5253613935eedfa9653c6`. Laufzeiten separat auf stderr. Fünf isolierte Änderungen im Arbeitsspeicher prüften Abstammung, Quellenentzug, gesperrte Kennungen, Elternwechsel und falsche Lieferung. Zunächst verdeckte die spätere EU-Prüfung eine ausgelassene Eingangsprüfung. Nach Prüfung des konkreten Ablehnungsgrundes erkannten die Tests alle fünf Änderungen.
