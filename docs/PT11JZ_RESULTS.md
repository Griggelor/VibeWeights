# PT11JZ · Getrennte Verfasser statt wiederholter Prüfungen

[Vorabplan und Quellen](PT11JZ_PLAN.md) · [Datenaufbereitung](../scripts/home11jz.py) · [Manifest](evidence/pt11/utility11jy/jz.json) · [Unabhängige Rechnung](evidence/pt11/utility11jy/verify_jz.py) · [Nachbau](COURSE11JY.md)

**40 der 60 Anliegen haben genug Material für fünf getrennte Verwendungen.** Auf den 19.738 verschiedenen, nach der JO-Kodierung nutzbaren Anfragen sind 684 unterschiedliche Kennungen vertreten. Vor der Auswahl der Klassen entfallen auf die zehn Gruppen 65, 58, 75, 70, 57, 68, 76, 71, 75 und 69 Kennungen. Diese Zahlen beschreiben Kennungen, keine Identitätsprüfung natürlicher Personen.

| Verwendung der 40 Klassen | Gruppen | verfügbare Vektoren | Verwendung je Klasse |
|---|---|---:|---|
| Eigener Erstunterricht und beide Geber | 0–5 | 10.197 | 12 + 10 + 10 ohne Wiederholung je Ziehung |
| Spätere eigene Lehre | 6 | 2.174 | erste 6 |
| JY | 7 | 1.474 | erste 10 |
| KD | 8 | 1.927 | erste 10 |
| KG und anschließende KI-Diagnose | 9 | 2.092 | erste 10 |

Jede Prüfung zählt 400 unterschiedliche Eingaben. Dieselben Anfragen werden mit acht verschiedenen Lerngruppen beantwortet. Die Gruppe einer Kennung hängt ausschließlich von ihrem Hash ab. Die beiden Geber und der Empfänger haben im gemeinsamen Erstpool getrennte Beispiele, können aber dieselben Verfasser haben. Die Gruppen 6 bis 9 sind davon und untereinander getrennt. Das Archiv enthält die Anzahlen und Fingerabdrücke der fünf vollständigen Mengen, keine einzelnen Anfragen oder Kennungen. In Teilmengen benutzter Prüfgruppen werden verbleibende Fälle nicht als neue Verfasserreserve gezählt.

## Ursache und Gegenprobe

Die [erste Fassung](https://github.com/Griggelor/VibeWeights/commit/a4e487f62ea9dd84c9c890bd6b8d5ffe583954d0) prüfte die beiden Textfelder auf leere Zeichenketten. 77 Datensätze enthielten in beiden Feldern stattdessen den Text „null“. 76 davon entfielen als Wiederholungen. Ein Vektor blieb in der Klasse für Wetterfragen und wurde in Schule 27852 einmal für Geber A verwendet. Die Kennung war dadurch kein brauchbarer Nachweis für eine Person.

Die [Korrektur](https://github.com/Griggelor/VibeWeights/commit/0c2a9de958e256ce4f2e6bc72cd4a0d15d66f4c6) entfernt alle 77 vor der Dublettenkontrolle. Der Ausschluss nach Status oder fehlenden Feldern steigt von 5.540 auf 5.617. Nach Abgleich mit 36.373 unterschiedlichen früheren Vektoren entfallen weitere 215. Innerhalb des Bestands verbleiben 146 Wiederholungen gegenüber zuvor 222. Die 40 Klassen, spätere Lehre und alle Prüfgruppen einschließlich ihrer Reihenfolge bleiben bytegleich. Durch die neue Länge eines Unterrichtspools können auch weitere Ziehungen dieser Klasse anders ausfallen. Deshalb wurde der gesamte JY-Lauf wiederholt.

Der separate Prüfer rekonstruiert aus allen sechs Originaldateien den neuen Stand, einschließlich der 19.738 Vektoren und aller Gruppen. Ein veränderter Gruppenumfang wurde abgewiesen. Negativtests erfassen ungültige, leere, alphabetische und nichtkanonische Kennungen und die falsche Eingabedatei. Gleiche Vektoren sind ausgeschlossen. Ähnliche Sätze, inhaltliche Überschneidungen und mehrfach registrierte Personen bleiben möglich. Der Versuch nutzt eine eigene Teilaufgabe des in [JZ.1](PT11JZ_PLAN.md) genannten Bestands.

**Reserve nach KG.** Keine weitere unberührte Verfassergruppe in dieser Aufteilung. Eine spätere Bestätigung benötigt unabhängig beschaffte Beispiele oder einen getrennten Bestand. KI erklärt Bekanntes und beansprucht keine neue Bestätigung.
