# PT11EQ3 · Belegwiedergabe und Grenzen der Ablehnung

[Plan](PT11EQ3_PLAN.md) · [Archiv](../src/vibeweights/retention11eq3.py) · [Versuch](../scripts/retain11eq3.py) · [Tests](../tests/test_retention11eq3.py) · [Ausgangsversuch](PT11EQ_RESULTS.md)

**Entscheidung.** Die Wiederherstellung gelang in 16 von 16 Fällen einschließlich Rücknahme. Die zusätzlichen Formulierungen verhinderten 32 falsche Zusagen. Sie kosteten 16 vorher richtige Antworten auf Sätze mit zwei verschiedenen Vorgängen. Keine allgemeine Aktivierung.

## Was bleibt nach einem Neustart?

Ein selbstständiger Belegstand enthält die EL-Elterninstanz, alle EQ-Unterrichtszeilen, Bezüge zwischen Ablehnungen, Kontrollantworten und die erwartete Kennung des resultierenden Verbunds. Der Host bewahrt die Prüfsummen von Belegstand und Elterninstanz separat auf. Die Wiedergabe prüft beide, rekonstruiert durch die bisherigen Funktionen für Vorschlag und Bestätigung die Köpfe und Sperren und vergleicht den neuen Stand mit der kanonischen Darstellung. Zusätzliche Daten oder ein abweichender Kopf führen zum Abbruch. Eine Ablehnung benötigt einen Prüfsatz anderer Herkunft, der genau eine Sperrwortmenge erweitert und ohne Erweiterungssperre eine Antwort auslösen würde. Die Verbindung zweier Formulierungen ist eine Lehreraussage. Das Verfahren legt keine allgemeine Synonymliste an.

Für den lokalen Versuch bewahrt der Host die zurückgegebenen Bytes und beide Prüfsummen auf.

```python
from hashlib import sha256
from vibeweights.retention11eq3 import pack, restore

raw = pack(base, training, checks, links=[(2, 4), (2, 5)])
pin, parent_pin = sha256(raw).hexdigest(), base.pin
# Beim Laden kommen die erwarteten Prüfsummen vom vertrauenswürdigen Host.
branch = restore(raw, pin, parent_pin)
original = branch.rollback()
```

Die Indizes beziehen sich auf die Unterrichtszeilen dieses Versuchs, beginnend mit null. Rohtexte bleiben im Belegstand erhalten. Nur synthetische Daten verwendet. Die Kennungen sichern die Zuordnung zu einem erwarteten Stand. Eine echte externe Herkunftsprüfung, Verschlüsselung, Schutz vor Rückspielen beider alten Prüfsummen, konkurrierende Schreiber und atomare Veröffentlichung sind offen. Die Archivform deckt einen binären EQ-Zweig mit einem Hinweis und einer Gruppe zusammengehöriger Ablehnungen ab.

## Messung

Die KI-Versuchsleitung verwendete die vier bereits bekannten EQ-Themen mit beiden Rollenbelegungen und konstruierte neue Prüfsätze. Simulierte Quellen lieferten den Unterricht. Einmal nur „probe vertagt“, danach zusätzlich „pruefung verschoben“ und „kontrolle ausgesetzt“, jeweils mit getrennten Bestätigungen. Pro Zweig steigt der Aufwand von acht auf zwölf Rückmeldungen. Alle acht Belegstände je Arm umfassen zusammen 7.512 beziehungsweise 9.248 Bytes einschließlich mehrfach gespeicherter Elternstände. Keine Schätzung realer Lehrzeit.

| Prüfgruppe je Arm | Ursprünglicher Zweig | Erweiterter Zweig |
|---|---:|---:|
| Rollen in alten und neu erlernten Kontexten | 24 richtig | 24 richtig |
| Umstellungen und Zusätze zur ersten Ablehnung | 16 Enthaltungen | 16 Enthaltungen |
| Neue Fassungen der zwei zusätzlich bestätigten Aussagen | 32 falsch | 32 Enthaltungen |
| Harmlose Nachbarn mit einzelnen Sperrwörtern | 32 richtig | 32 richtig |
| Harmlose getrennte Vorgänge mit beiden Sperrwörtern | 16 richtig | 16 unbegründete Sperren |
| Vollständig neue Formulierungen | 16 falsch | 16 falsch |

Der Satz „ofen pruefung bestanden lieferung verschoben“ enthält beide Sperrwörter. Das Verschieben betrifft die Lieferung. Die Wortmenge verliert diese Zuordnung. Bei „abnahme aufgeschoben“ fehlt hingegen jeder belegte Bezug. Die erste ungeklärte Frage ist daher die Zuordnung eines Prädikats zu seinem Gegenstand bei mehreren Vorgängen. Diese konstruierten Fälle sind keine Messung natürlicher Fehlerhäufigkeiten.

## Nachbau und Gegenproben

```sh
export PYTHONPATH=src:scripts
PYTHONHASHSEED=3 python scripts/retain11eq3.py
PYTHONHASHSEED=109 python scripts/retain11eq3.py
python -m unittest tests.test_retention11eq3 tests.test_discovery11eq tests.test_demand11eo tests.test_experts11el tests.test_inquiry11ek tests.test_pipeline11eo
python scripts/discover11eq.py --host ../host
```

Python 3.12.16 auf CPU. Der Versuch schreibt seine 16 Stände in ein temporäres Verzeichnis. Ein neuer Interpreter im isolierten Modus erhält Fragen und Prüfsummen, liest die Dateien, beantwortet die Fragen über den EQ-Zweig und vergleicht nach Rücknahme auch die alten Antwortpfade anhand der Elternkennung und der Antwortwerte. Der aufrufende Prozess prüft die Übereinstimmung aller 272 Rollenentscheidungen einschließlich Grund und Kopf sowie der Elternantworten. Keine zusätzliche Modellinferenz im EQ3-Lauf. Nach Auswertung entfernt der Versuch die temporären Stände.

Beide JSON-Ausgaben einschließlich Zeilenumbruch ergaben SHA-256 `e8846f5d3a029e810531670016ec45d848d1302ef9ec5e164f531bb04ef6ebbb`. Die unveränderte EQ-Referenz mit Empfänger ergab erneut `d12e44a421d9930be2c822f9e31f6844c10e5c959f23ef669bf438e0c4f9df91`. 28 Tests in 2,18 Sekunden bestanden, keine ausgelassen. Geprüft wurden auch abgeschnittene Bytes, andere Eltern, falsche Kopfkennung, fehlende oder abhängige Bestätigung, wirkungslose Prüfung, widersprüchlicher Unterricht und beschädigte Verknüpfungen selbst bei neu berechneter Archivprüfsumme.

## Nachprüfung der Freigabe

Zwei unabhängige Gegenproben scheiterten zunächst. Trotz bestätigter Anker ließ sich eine weitere positive Prüfung durch eine neu gelernte Ablehnung verdecken. Außerdem konnte der losgelöste aktive Rat als Elternstand dienen, obwohl ihm die Erweiterungssperren fehlten. EQ lehnt jetzt den gesamten Vorschlag bei einem solchen Widerspruch im Unterricht oder in den Prüfbelegen ab. Normale Kontextkonflikte dürfen sich weiterhin enthalten. Die Prüfung greift auch beim Laden eines früheren Belegstands.

Der Einzelzweigvertrag reserviert das Präfix `eq-` in der Elternschule. Sobald eine entsprechende Welt im Router steht, verweigern Vorschlag und Archivierung den Anschluss, auch bei inzwischen abgeschaltetem Kopf. Neue Versuche können vom vollständigen ursprünglichen Elternstand nach `rollback()` ausgehen. Mehrstufiges Weiterlernen mit vererbten Sperren bleibt offen. Nach der Korrektur bestanden 30 Tests in 2,47 Sekunden. Beide oben angegebenen Prüfsummen blieben unverändert. Die Übersperrungen auf bisher ungesehenen Sätzen bleiben bestehen.

## Gemeinsamer Empfänger

Eine zusätzliche Gegenprobe simuliert eine geänderte Wiederherstellung ohne Ablehnungen. Die Rekonstruktion vergleicht die Sperrmengen mit den Unterrichtsbelegen und prüft das tatsächliche Verhalten auf den Erweiterungen. [EU](PT11EU_RESULTS.md) führt vollständige Belegstände mit denselben Eltern zusammen und testet die Rücknahme einzelner Beiträge.
