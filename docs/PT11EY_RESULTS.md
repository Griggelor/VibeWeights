# PT11EY · Weniger Cale-Zeilen, gleicher Lernertrag

[Vorabplan](PT11EY_PLAN.md) · [Native Auslese](../scripts/sparse11ey.py) · [Auftrag](../.github/workflows/pt11ey-ask.yml) · [Tests](../tests/test_sparse11ey.py) · [Alle Ergebnisse](evidence/pt11/selection11ev/sparse11ey.json)

**Entscheidung.** Der selektive R2-Eingang bleibt ein optionaler Ratgeber. Die Wahl der Lernfragen änderte sich. Gegen lokale Bestätigungsfragen, permutierte Teilwerte und einheitlichen Bonus ergab sich kein zusätzlicher Treffer. Der Nutzen der Gewichte ist in dieser Prüfung nicht nachgewiesen. Das frühere [1/24 aus EH3](PT11EH_RESULTS.md) betraf eine andere Aufgabe und wird hierdurch nicht verbessert.

## Was wurde vorher ausgewählt?

Drei getrennt arbeitende KI-Autoren verfassten [Sternwarte](../scripts/fresh_sternwarte.json), [Tauchgang](../scripts/fresh_tauchgang.json) und [Weberei](../scripts/fresh_weberei.json). Der Lernende priorisierte offene Wortfragen und Bestätigungsfragen nach voraussichtlicher Wiederverwendung je Kommunikationsbit aus dem öffentlichen Aufgabenvorrat. Das aufgerundete obere Viertel lieferte 32 Einträge. Drei bereits belegte Wörter dienten als Anker. Nur diese 35 Eingaben gingen in die reduzierte Auslese. Die Werte werden innerhalb dieser Auswahl neu zentriert. Die übrigen erhalten keinen Bonus.

Der Workflow verschiebt vor der Auslese Lehrantworten, Prüfung und Rohgruppen an einen anderen Ort. Er startet für jede Auslese einen eigenen Prozess, entfernt dann die Spenderdateien, setzt die Hinweise zusammen und beginnt den Unterricht. Danach werden der öffentliche Vorrat, die Antworten und die Hinweise entfernt. Prüfung und Wiederholung laden den Empfänger getrennt. Das ist eine organisatorische Trennung der Datenpfade in einem vertrauenswürdigen Prozessverbund. Die Versuche ersetzen keine unabhängige menschliche Bewertung.

## Physischer Aufwand

| W8-Eingang | Wörter | Verschiedene Gewichtszeilen | Gelesene Nutzbytes | Erste Reihenfolge | Umgekehrte Reihenfolge |
|---|---:|---:|---:|---:|---:|
| Vollständig | 157 | 225 | 489.600 | 1,944 s | 1,908 s |
| Teilmenge | 35 | 61 | 132.736 | 1,920 s | 1,869 s |

72,89 Prozent weniger Nutzbytes im Zeilenleser. In beiden Fällen wurden weiterhin 2.584.136.912 Byte Gewichte und 4.827.458 Byte Tokenizer geprüft. Der Download je Auftrag blieb bei 2.588.964.370 Byte und dauerte 8,32 bzw. 6,33 Sekunden. Die Auslesezeiten schließen die vollständige Prüfung ein. Zwei Durchläufe und mögliche Betriebssystem-Caches reichen für keine belastbare Latenzaussage. Weder Download noch Speicherbedarf sind um 72,89 Prozent gesunken. Es gab keinen fremden Modellprozess. R2-Revision `5b39047f897f55256877fd3b2c8127516fe4d198`. Keine Gewichtsdateien im Repository.

## Wirkung bei 144 Bit und separat bei zwölf Kontakten

| Verfahren | Treffer von 36 | Kosten | Fehlzusagen auf 15 offenen Fällen | Verlorene alte Treffer |
|---|---:|---:|---:|---:|
| Lokale Bestätigungsfragen | 13 | 23 | 0 | 0 |
| Vollständige Auslese | 13 | 23 | 0 | 0 |
| Permutation der Vollauslese | 6 | 30 | 0 | 0 |
| Teilmenge | 13 | 23 | 0 | 0 |
| Permutation innerhalb der Teilmenge | 13 | 23 | 0 | 0 |
| Einheitlicher Bonus | 13 | 23 | 0 | 0 |

Jede Zeile ergab dieselben Werte bei beiden Grenzen und jeder der 16 Reihenfolgen. Es handelt sich um wiederholte Entscheidungen auf denselben Aufgaben. 14 Verfahren, zwei Budgets und 16 Reihenfolgen ergeben 448 Verläufe. Alle 288 lokalen Verläufe lassen sich ohne Spender wiederholen. Die fünf gleich guten Verfahren verbrauchten jeweils 108 gesendete und 34 empfangene Bit bei zwölf Aufrufen. Die Teilmenge fragte elf Wörter und eine Gegenprobe ab. Sie ließ 23 lösbare Szenen offen und verwechselte kein Thema. Auf den daraus erzeugten Ereignissen des ersten Starts gelangen 312 von 864 Anwendungen. Die übrigen 552 blieben offen.

Der lokale und der einheitliche Arm erhielten denselben Dialog. Die Teilmenge änderte Dialog und Endmodell gegenüber dem lokalen Arm. Eine Permutation ihrer Werte änderte den Dialog erneut und führte zum gleichen Endmodell wie die Teilmenge. Deshalb lässt sich der Verlust bei der großen Permutation allein nicht als eigener Transfervorteil auslegen.

## Wiederholung und Gegenproben

[Erster Auftrag](https://github.com/Griggelor/VibeWeights/actions/runs/52176083422) mit Teilmenge zuerst. In der Gegenprüfung ließ die frühe Fassung unplausible Meldungen wie eine kopierte vollständige Eingabeliste oder eine negative Bytezahl zu. Die Eingangsprüfung rekonstruiert nun das erwartete Inventar, kontrolliert die Auslesedaten und bindet Hinweise und Bericht. [Wiederholung](https://github.com/Griggelor/VibeWeights/actions/runs/52176576115) mit umgekehrter Reihenfolge. Beide heruntergeladenen Berichte waren bytegleich, SHA-256 `ca895f83dfcdd70a806bb6ef7a7236474110e35b24fc93ffeb10c27ed849dfb5`. Der dauerhafte Beleg liegt im Repository. Die GitHub-Artefakte können ablaufen.

Für die nächste Auslese zuerst bestimmen, wo der lokale Frageplan unsicher ist und ein abweichender Vorschlag den erwarteten Nutzen überhaupt verändern kann. Eine zusätzliche Auslese bei bereits gleichem Ergebnis ist nicht gerechtfertigt. Neue menschliche Aufgaben, ein belegter Vorteil außerhalb dieser Gruppen und Messungen auf der Zielhardware bleiben offen.
