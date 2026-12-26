# PT11BP · Nützliche Hörköpfe einzeln ersetzen und zurücknehmen

**23 gezielte Wechsel gelangen. Alle 23 ließen sich nach weiterem Lernen und einem Neustart zurücknehmen.** Über beide Reihen stieg die Zahl richtiger Zielantworten von 7.053 auf 7.318 von 8.000. Auf anderen Stimmen gingen fünf zuvor richtige Antworten verloren. Der Schutz greift unvollständig und nur eine der beiden Reihen erfüllt alle vorab festgelegten Anforderungen. Studio bleibt unverändert.

[Versuchsplan](PT11BP_PLAN.md) · [Daten](evidence/pt11/upgrade11bp/upgrade.json) · [Journal](../src/vibeweights/upgrade11bp.py) · [Messung](../scripts/upgrade11bp.py) · [Nachbau](COURSE11BP.md) · [Verkleinerte Reserve](RESERVE11BP_RESULTS.md) · [Sprachunterricht](USAGE11BP_RESULTS.md)

## Was der Empfänger gewonnen hat

Jede Reihe umfasst 20 Aufteilungen derselben sechs Stimmen. In jeder Linie lernt der Empfänger A1 und anschließend C. Der Spender erhält dieselbe Basis und A1, bildet nur den Ausgang mit 160 weiteren Bild-Ton-Paaren fort und liefert A2. B entsteht erst nach dem Wechsel. Die ursprüngliche Zuständigkeit von A1 beruht bereits auf allen 200 **unbeschrifteten** A-Merkmalen. Dem Empfänger fehlen beim Import die zusätzlichen Bildzuordnungen. Er braucht eigene Vergleiche. Diese Laboraufteilung isoliert die Änderung des Ausgangs. Sie simuliert keine neue Person.

| Arm | Zieltreffer Reihe 600 | Zieltreffer Reihe 700 | Frühere Treffer außerhalb A verloren, 600 / 700 |
|---|---:|---:|---:|
| Ohne A | 3.081 | 2.945 | 4 / 1 |
| A1 beibehalten | 3.504 | 3.549 | 0 / 0 |
| A2 zusätzlich | 3.539 | 3.664 | 2 / 2 |
| A2 immer ersetzen | 3.664 | 3.711 | 9 / 3 |
| Lokal ab A1 nachlernen | 3.664 | 3.711 | 9 / 3 |
| Lokal ab Basis auf den 160 Paaren | 3.623 | 3.664 | 12 / 5 |
| Absichtlich falscher Ausgang, erzwungen | 630 | 515 | 100 / 80 |
| **Geprüfter Ersatz, volle Reserve** | **3.627** | **3.691** | **5 / 0** |
| Geprüfter Ersatz, zufälliges Fünftel | 3.642 | 3.691 | 5 / 0 |
| Geprüfter Ersatz, gezieltes Fünftel | 3.642 | 3.691 | 5 / 0 |

Je Zielspalte 4.000 Wertungen. Die Seitenprüfung umfasst je Reihe 6.000 alte und je 4.000 C- und B-Aufnahmen. Alle Änderungen zählen relativ zu A1 mit C und B. Die aktive Version mit voller Reserve gewann auf A 148/157 Einzelantworten und verlor 25/15. Von 23 Annahmen verbesserten 22 die Zielbilanz, eine blieb gleich. In Reihe 600 verloren die alten Stimmen einen Treffer, C einen und B drei. In Reihe 700 gab es keine solchen Verluste. C und B gewannen dort je eine Antwort. Die Rollback-Garantie betrifft die Gewichte nach Rücknahme. Sie garantiert keinen verlustfreien Betrieb während des Upgrades.

- **Bedarf.** A1 war laut eigenen Vergleichspaaren in 18/20 und 20/20 Linien nützlich. Nur dort war Ersatz zulässig. In den tatsächlich ausgewählten 9/14 Linien trug schon A1 auf dem späteren Test netto 244/471 Treffer gegenüber dem Zustand ohne A bei. Alle 40 künstlich verschlechterten Angebote wurden zurückgewiesen.
- **Nutzenhürde.** Erzwungener Ersatz auf den Linien mit nützlichem A1 ergab netto +159/+162. Der geprüfte Wechsel bewahrte davon +123/+142, also 77,4 % und 87,7 %. In der ersten Reihe fehlen fünf Treffer zur geforderten 80-%-Grenze. Die Fünftelreserven ließen dort beide zusätzlich Linie 27790 passieren. Diese nachträgliche Beobachtung ändert den Primärbefund nicht.
- **Kausalität.** Beim erzwungenen Ersatz kam A2 in 3.423/3.453 der jeweils 18.000 gemischten Fälle zum Einsatz. Auf denselben Fällen gewann A2 gegenüber A1 203/185 Antworten und verlor 47/24. Gegenüber ausgeschaltetem A gewann A2 619/790 und verlor 65/28. Außerhalb seiner tatsächlichen Zuständigkeit änderte sich keine Ziffer. Das ist eine vollständige gepaarte Gegenrechnung auf festen Aufgaben. Der Versuch schätzt keine laufende statistische Stilllegungsgrenze.
- **Bloßes Hinzufügen.** Die identischen Zugangssignale erzeugen Gleichstände. VWP2 entscheidet nach der sortierten Kopfkennung. A2 kam in der Parallelkontrolle nur in 9/13 Linien zum Zug. Die Wahl der Revision muss unabhängig von dieser Sortierung sein.
- **Lokale Alternative.** Bei identischen Lernpaaren und gleichem Start erzeugte lokales Weiterlernen in allen 40 Linien bytegleich denselben Zustand. Der Vorteil besteht hier in der Übertragbarkeit ohne erneute Übergabe der Lernpaare. Eine Rechenersparnis des gesamten Systems ist nicht belegt.

## Zuständigkeit und Fehlerfälle

Das lokale SQLite-Journal hält Basis, undurchsichtige synthetische Profil- und Kernmarker sowie unabhängige Kapselrevisionen. Nur die aktive VWP2-Population geht in den separaten Inferenzprozess. Ein Angebot nennt den vollständigen geprüften Elternstand, lokalen Platz, Revisionsnummer, bisherigen Kopf und Herkunft. Die Basis ist durch VWH1 gebunden. Nach der Prüfung auf einer Kopie vergleicht der Schreiber den Zustand in einer Transaktion erneut. Jede Rücknahme erzeugt eine neue Revision. Alte Angebote bleiben auch bei identischen Gewichten ungültig. Eine spätere unabhängige Aufnahme darf bestehen bleiben. Überlappende Abhängigkeiten werden noch abgewiesen.

Der erste Review fand drei Fehler. Ein anderer Platz konnte A1 nach dem Upgrade belegen und die Rücknahme blockieren. Ein vollständig abgeschnittenes Journalende reaktivierte einen alten Elternstand. Eine normale Quelle konnte sich als interne Rücknahme bezeichnen. Alle drei Gegenproben schlugen vor der Korrektur fehl. Jetzt gilt die Zugehörigkeit eines Kopfs über seine gesamte Lebensdauer. Die Transaktion pflegt eine getrennte Endkennung und die Herkunft der Rücknahme ist reserviert. [Tests](../tests/test_upgrade11bp.py) decken auch beschädigte oder doppelte Lieferungen, fremde Basis, veraltete Angebote, konkurrierende Aufnahme, Abbruch nach den Schreiboperationen und tatsächlichen Prozessabbruch vor Commit ab.

Für alle 40 Linien verglich ein frischer Prozess den gespeicherten Zustand beziehungsweise die Rücknahme mit A1+C+B. Alle 23 aktivierten Wechsel ergaben nach Rücknahme exakt die Kontrollbytes. Die anderen 17 blieben beim alten Kopf. Auch erzwungene Kopien ließen sich in allen 40 Fällen zurückbauen. Ein weiterer isolierter Prozess reproduzierte alle Vorhersagen des tatsächlich gewählten Modells. Die Markerkontrolle ist kein Test echter persönlicher Studioprofile. Vertrauenswürdige lokale Datenbank und kontrollierte Testquellen vorausgesetzt. Keine Authentisierung, kein Schutz gegen vollständiges externes Zurückspielen, keine Netzfreigabe. Alte Kapseln bleiben absichtlich im Journal. Beim Lesen wird dessen Historie erneut verarbeitet.

## Aufwand

5.232 Byte je Kapsel inklusive Dateiprüfung, ohne Transportprotokoll. Die aktive Population benötigt mit drei Köpfen 38.644 Byte, parallel 43.808. Je Anfrage drei beziehungsweise vier Zugangstests und eine gewählte Ausgabe. Das lokale Journal vor Rücknahme maß 49.152 oder 61.440 Byte. Die 350 Schutzaufnahmen beanspruchen 1.344.000 Byte FP64, die kleineren 70 je 268.800 Byte. Hinzu kommen für den Vergleich 100 A-Merkmalszeilen mit 384.000 Byte und die Bildurteile. Null simulierte Rückfragen, vorhandener Bildleser und künstliche Paarung vorausgesetzt.

Median in Millisekunden Prozess-CPU für Reihe 600 / 700. Bildung und Verpackung beim Sender 3,97 / 4,83. Lokale Wiederholung 3,72 / 4,43. Empfängerprüfung einschließlich Journal 12,05 / 14,81. Auswertung aller zehn Arme auf je 900 Fällen zusammen 35,05 / 37,14. Ohne Netzkosten, Gründung, Bildvorbereitung und Neustart. Keine Energiemessung oder Strix-Halo-Messung. Die erste vollständige Ausführung dauerte 35,39 Sekunden. Die Wiederholung lieferte bis auf Zeitangaben dieselben Daten. Im JSON steht jedes Tripel für richtige, gewonnene und verlorene Antworten. Unter paired steht die Zahl der Aktivierungen an erster Stelle.
