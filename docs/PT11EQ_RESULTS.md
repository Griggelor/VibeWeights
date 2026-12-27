# PT11EQ · Eine neue Spezialisierung aus Rückmeldung

[Vorabplan](PT11EQ_PLAN.md) · Ausgang 4ee85848. Lokaler Versuch auf CPU, ohne Änderung am Weltbildkern. Ein KI-Bearbeiter entwickelte Lernregel, künstliche Themen, Prüfungen und Rollenaufträge. Die Lehrer sind simuliert. Der Lernende erzeugt aus den Rückmeldungen eine interne Kennung, ermittelt Übereinstimmungen und entscheidet über den Zweig. Er kennt zwei erlaubte Rollen und die bisherige Schule. Es gibt keine Weltkennung für das neue Thema im Unterricht.

## Reproduktion

Vom Repository aus ausführen. Für den zweiten Lauf das vorhandene EF-Empfängerverzeichnis angeben.

```sh
export PYTHONPATH=src:scripts
python scripts/discover11eq.py
python scripts/discover11eq.py --host ../host
python -m unittest tests.test_discovery11eq tests.test_demand11eo tests.test_experts11el tests.test_inquiry11ek tests.test_pipeline11eo
```

Der zweite Lauf prüft zusätzlich 2.080 Ereignisübersetzungen mit dem geladenen Empfänger, je zwei Rollenanordnungen und Satzrichtungen. Sie stimmten mit der lexikalischen Wahl einschließlich Enthaltung überein. Das sind keine weiteren unabhängigen Beispiele. Mit PYTHONHASHSEED 7 und 11 ergab die JSON-Ausgabe einschließlich Zeilenumbruch dieselbe SHA-256-Summe d12e44a421d9930be2c822f9e31f6844c10e5c959f23ef669bf438e0c4f9df91. 23 Tests in 1,94 s erfolgreich, keine Auslassungen. Eigene Gegenprüfungen umfassen vertauschte Reihenfolge, Wiederholung, falsche Herkunft, Widerspruch, unbestätigten Vorschlag, Verlust eines alten Treffers und Rücknahme.

## Befund

EO meldete beim Paar „ofen ton glasur“ und „ton glasur“ keinen Bedarf, trotz eines unbelegten Kontextes und eines routinierten Fehlers im alten Kopf. Als selbstsicher zählt hier eine eindeutige EL-Rollenwahl, deren Fehler erst die spätere Rückmeldung zeigt. Keine kalibrierte Wahrscheinlichkeit.

Vier getrennte neue Wortpaare aus Keramik, Windkraft, Metallurgie und Eis mit zwei vertauschten Rollenbelegungen. Jeder Lauf startet mit denselben zwei EK-Welten. Die Texte der Prüfung gelangen erst nach der Entscheidung in die Auswertung. Die Themen folgen gemeinsamen Schablonen und stammen vom selben Autor. Pro Arm 32 neue Entscheidungen, darunter acht Mischungen mit einem alten Anker.

| Verfahren | Freigaben | Richtig | Falsch | Offen | Alte Treffer | Fehler bei Ablehnung und Erweiterung |
|---|---:|---:|---:|---:|---:|---:|
| Unverändert | 0/8 | 0 | 8 | 24 | 16/16 | 8/24 |
| Satz | 0/8 | 0 | 8 | 24 | 16/16 | 8/24 |
| Kürzestes gemeinsames Wort | 8/8 | 16 | 0 | 16 | 16/16 | 0/24 |
| Längstes gemeinsames Wort | 8/8 | 16 | 0 | 16 | 16/16 | 0/24 |
| Satz mit Gegenbeispiel | 8/8 | 24 | 0 | 8 | 16/16 | 0/24 |

Die Antwort zur Szene mit „ofen heute ton brennschale“ und die zur offenen Szene mit beiden Fachwörtern liefern auch „heute“ als möglichen Anker. Der Satzversuch scheitert an dessen fehlender Einzelbestätigung. Beim Kontrast „ofen heute“ ist die andere Rolle richtig. Das entfernt den Störhinweis bereits im Vorschlag. Kurze und lange Fragen wählen automatisch anhand der Wortlänge. Alle aktiven Versuche erhalten zwei Auskünfte und eine Ablehnung, der Kontrast eine zusätzliche Auskunft. Vier weitere Prüfantworten pro Vorschlag. Kein kostenbereinigter Vorteil belegt. Bei 24 unbekannten, widersprüchlichen oder verneinten Kontrollen pro Arm stets Enthaltung.

## Grenzen

Zwei verschiedene Herkunftskennungen sind erforderlich, eine weitere Herkunft muss jeden Anker einzeln an anderer Szene bestätigen. Altproben müssen erhalten bleiben. Die Kennungen belegen keine reale Quellenunabhängigkeit. Ein Versuch betrifft eine neue Bedeutung eines Hinweises. Keine automatische Aufteilung mehrerer gleichzeitiger Themen. Bekannte und neue Signale zusammen führen weiterhin zur Enthaltung. Die Gültigkeit über weitere Bereiche ist offen.

Eine explizite Ablehnung wirkt im angenommenen Zweig über Wortmengen auch nach Umstellung und Erweiterung. Vollständiger Austausch durch „pruefung verschoben“ statt „probe vertagt“ ergibt in **jedem Arm acht falsche Zusagen aus acht**. Nächster Gegenversuch mit getrennt belegten Umformulierungen und harmlosen Nachbarsätzen. Das zusätzliche Enthaltungsverhalten benötigt den EQ-Zweig. Der EL-Rundlauf serialisiert Router und Köpfe, die Erweiterungssperre bleibt im Arbeitsspeicher. Eine Rücknahme liefert die unveränderte Elterninstanz einschließlich alter Fehler. Keine dauerhafte Aktivierung oder Neustartgarantie. Cale wird getrennt untersucht.

[Nachprüfung der Freigabe](PT11EQ3_RESULTS.md#nachprüfung-der-freigabe) · Lehr- und Prüfaussagen, die einer neuen Ablehnung widersprechen, verhindern jetzt die Aktivierung. Ein isolierter EQ-Rat ist als Elternstand gesperrt. Die ursprüngliche Messung blieb bytegleich.

## Anschlussversuche

[EQ3](PT11EQ3_RESULTS.md) prüft nun den Wiederanlauf einschließlich Erweiterungssperren. [EU](PT11EU_RESULTS.md) führt mehrere vollständig belegte Beiträge auf einem gemeinsamen Elternstand zusammen. [EQ2](PT11EQ2_RESULTS.md) prüft den unabhängigen R2-Ratgeber getrennt.
