# PT11FG · Wann darf ein zurückgenommener Einwand wieder zählen?

[Vorabplan](PT11FG_PLAN.md) · [Verlauf und Speicher](../src/vibeweights/reopen11fg.py) · [Messung](../scripts/reopen11fg.py) · [Tests](../tests/test_reopen11fg.py) · [Daten](evidence/pt11/allocation11ff/reopen11fg.json)

**Ergebnis.** Die frühere Auskunft wird nach Rücknahme wieder verwendet. Eine neue, zeitlich gültige und unabhängige Beobachtung kann sie vorübergehend zurückstellen. Bei zwei aktiven Quellen erhält der gelernte Vergleich gegenüber einer Sperre bei jedem Widerspruch 912 richtige Anwendungen mehr, lässt aber zehn weitere falsche zu. Das Primärziel ist erfüllt. Die Verbesserung lässt sich in diesem Versuch vollständig durch die Auswahl des verlässlicheren Zeugen erklären.

## Vergleich und Grenzen

Die frühere [Fehlerzählung zu FA](evidence/pt11/assessment11fa/errors11fa.json) ergab 518 falsche Anwendungen nach Rücknahme. Das war der Anlass. Die folgenden Zahlen stammen aus anderen Verläufen und sind kein Vorher-Nachher-Vergleich dieser 518 Fälle.

- Die Versuchsleitung simuliert vier Lehrverläufe und drei Rückmeldungsprofile. Nur tatsächlich zurückgezogene Meldungen zu beantworteten Fällen kommen in die Auswertung. Bei einem Bedeutungswechsel wechselt die richtige Rolle nach der Rücknahme mit Wahrscheinlichkeit 0,2. Der übliche Verlauf und der Wechsel teilen sich die Vorgeschichte. Zwei neue Quellen irren mit Wahrscheinlichkeit 0,07 und 0,31. Der Kopf erfährt diese Wahrscheinlichkeiten nicht.
- 96 frühere Verläufe der Starts 216 bis 239 liefern 288 geklärte Fälle mit 576 simulierten Urteilen. 40 ursprüngliche Antworten waren falsch, 248 richtig. Pro Quelle speichert der Kopf getrennt, wie oft sie eine falsche und eine richtige Antwort beanstandete oder bestätigte. Die erste meldete 37 von 40 Fehlern und widersprach 13 von 248 richtigen Antworten. Die zweite meldete 23 Fehler und widersprach 92 richtigen Antworten.
- Bei aktiver Evidenz kombiniert das Verfahren die Grundhäufigkeit mit den nach Quelle und Richtung geschätzten bedingten Häufigkeiten. Jede Kategorie erhält einen zusätzlichen Zählwert. Bei einem Verhältnis richtig zu falsch unter vier setzt es die Antwort aus. Bei fehlender Evidenz gilt immer die ursprüngliche Antwort. Der Fehlerpreis entspricht der Messung. Es handelt sich um eine abnehmbare Bewertung. Sie erzeugt keinen Ersatzinhalt.
- Starts 304 bis 319 liefern 192 Verläufe mit 541 Rücknahmen und 1.082 neuen Beobachtungen. Die zusätzlichen Stimmen sind simuliert und außerhalb des FF-Budgets. Alle Vergleiche greifen auf dieselben Stimmen zu. Ungeprüfte Fortsetzung und Weiternutzung nach Rücknahme sind für diese unveränderten Antworten identisch. Bei einer fehlenden Quellenkalibrierung verweigert der Speicher die Aufnahme. Ob sich das Einholen der Stimmen wirtschaftlich lohnt, ist offen.

## Verlauf und Messwerte

Jede Zelle enthält richtige / falsche / offene Anwendungen. Dieselben 3.366 Verwendungen werden pro Phase bewertet. Die Summe der drei mittleren Phasen ist kein unabhängiger Stichprobenumfang.

| Phase | Weiterverwenden | Bei jedem Widerspruch aussetzen | Gelernt |
|---|---:|---:|---:|
| Ursprüngliche Rücknahme | 2.752 / 614 / 0 | 2.752 / 614 / 0 | 2.752 / 614 / 0 |
| Erste Quelle | 2.752 / 614 / 0 | 2.552 / 18 / 796 | 2.552 / 18 / 796 |
| Beide | 2.752 / 614 / 0 | 1.640 / 8 / 1.718 | 2.552 / 18 / 796 |
| Nur zweite nach Rücknahme der ersten | 2.752 / 614 / 0 | 1.840 / 57 / 1.469 | 1.840 / 57 / 1.469 |
| Beide zurückgezogen | 2.752 / 614 / 0 | 2.752 / 614 / 0 | 2.752 / 614 / 0 |
| Drei aktive Phasen | 8.256 / 1.842 / 0 | 6.032 / 83 / 3.983 | 6.944 / 93 / 3.061 |
| Netto, richtig minus viermal falsch | 888 | 5.700 | 6.572 |

**Gruppen.** Erste und zweite Quelle allein liefern jeweils für beide Sperrverfahren dieselben Werte. Bei beiden aktiven Quellen reproduziert der gelernte Kopf immer die erste Spalte mit einer Quelle. Nach Freigabe gilt wieder die erste Spalte mit der Ausgangsantwort. Die oberen drei und unteren vier Zeilen gruppieren dieselben Daten auf zwei Arten.

| Gruppe | Fälle / Wechsel | Ausgang | Erste und gelernt bei beiden | Einfach bei beiden | Zweite allein |
|---|---:|---:|---:|---:|---:|
| Üblich | 175 / 0 | 1.087 / 0 / 0 | 1.015 / 0 / 72 | 694 / 0 / 393 | 766 / 0 / 321 |
| Fehlerhäufung | 191 / 0 | 761 / 431 / 0 | 697 / 10 / 485 | 412 / 8 / 772 | 476 / 42 / 674 |
| Bedeutungswechsel | 175 / 33 | 904 / 183 / 0 | 840 / 8 / 239 | 534 / 0 / 553 | 598 / 15 / 474 |
| stable | 141 / 9 | 746 / 153 / 0 | 692 / 2 / 205 | 482 / 2 / 415 | 536 / 10 / 353 |
| swap | 134 / 8 | 648 / 157 / 0 | 602 / 8 / 195 | 344 / 2 / 459 | 390 / 19 / 396 |
| recover | 143 / 10 | 770 / 157 / 0 | 746 / 2 / 179 | 482 / 2 / 443 | 506 / 16 / 405 |
| collapse | 123 / 6 | 588 / 147 / 0 | 512 / 6 / 217 | 332 / 2 / 401 | 408 / 12 / 315 |

**Gegenhypothese.** Bei zwei Gegenstimmen, nur erster Gegenstimme, nur zweiter Gegenstimme und zwei Bestätigungen ergeben sich Chancenverhältnisse von 0,245, 0,551, 39,188 und 88,209. Damit entscheidet bei beiden Quellen für alle möglichen Kombinationen die erste. Bei üblichem Verlauf wäre ungeprüfte Fortsetzung sogar fehlerfrei. Ein Zugewinn durch echte Kombination mehrerer Stimmen ist nicht belegt. Künftig Zuverlässigkeit innerhalb von Verläufen wechseln lassen und die beste bisher bekannte einzelne Quelle direkt vergleichen.

## Was einen Neustart überlebt

Der Host stellt die ursprüngliche Rücknahme, den Rat, die Herkunftsbeziehungen, eine zuverlässige Beobachtungszeit und eindeutige Belegkennungen bereit. Die Zeit bezieht sich auf die Beobachtung, nicht die Ankunft. Kopien, gemeinsame Vorfahren, gleiche Belege und alte Revisionen zählen nicht doppelt. Eine Quelle darf ihre aktuelle Stimme ersetzen oder ausdrücklich zurückziehen. Solange die Prüfung läuft, können unabhängige Stimmen zeitversetzt eintreffen.

Ein Gegenversuch meldete bei Zeit 25 einen neuen Fehler, zog ihn bei 26 zurück und lieferte danach einen fremden Bericht von Zeit 12. Die erste Fassung ließ ihn durch. Nach der Korrektur setzt die letzte Freigabe eine gemeinsame Zeitgrenze. Das vermeidet Wiedereröffnung durch alte Berichte. Ein jüngerer, unabhängiger Bericht bleibt zulässig.

`Timeline.ask` liest einen bestimmten historischen Stand. Für aktuelle Antworten prüft `Vault.ask` jedes Mal den maßgeblichen SQLite-Eintrag, die festgelegte Bewertung, den Rat und das getrennt gespeicherte Journal. Der Versuch lädt jeden Fall nach jeder Phase aus Bytes neu. Für einen demonstrativen Fall prüfen fünf frische Prozesse die Revisionen 0 bis 4. Die Antwortfolge ist „pilot“, dreimal offen und wieder „pilot“. Alte Anker bleiben verfügbar. Der Versuch prüft jede ursprüngliche Ratskopie auf unveränderte Bytes.

Die Arbeitskopie liegt getrennt von der Host-Datenbank. Erst nach vollständigem Schreiben und Synchronisieren erhält die Datei über einen lokalen Hardlink ihren endgültigen Namen. Bei konkurrierenden Schreibern kann nur einer denselben Vorzustand fortsetzen. Fehler beim Schreiben, vor der Veröffentlichung, beim Fortschreiben des Hoststands und das Zurückspielen einer alten Arbeitskopie wurden geprüft. Ein nicht erreichbarer Datenstand gibt keine Antwort frei. Die Garantie setzt einen vertrauenswürdigen Host mit aktuellem Anker voraus. Gleichzeitiges Zurücksetzen beider Speicher, Stromausfallsicherheit des Verzeichniseintrags, absichtlich falsche Herkunft und die Bereinigung verwaister Kopien sind offen.

## Nachbau

[Gesamtlauf und Fehlereinspielungen](COURSE11FF.md). Die ersten beiden Läufe dauerten 17,009 und 16,986 Sekunden. Nach der zusätzlichen Zeit- und Herkunftsprüfung 18,315 und 18,526 Sekunden. In allen vier Läufen ergab sich einschließlich Zeilenumbruch SHA-256 `13d5c703329c6cdd31adf2687fe647a2f2696d1eaedcc8cdc71b670a50aa8ab7`. Die zuletzt ergänzte Schreibprüfung ist im gemeinsamen Nachbau enthalten. Kein Eingriff in Weltbildkern oder aktive Population.
