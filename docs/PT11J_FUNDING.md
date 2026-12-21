# PT11J6 · Wann lohnt sich zusätzliche Rechenarbeit?

21. Dezember 2026 · [Vorabplan der ersten Reihe](PT11J_PLAN.md) · [Daten](evidence/pt11/strategy11j.json)

Die erste Reihe erlaubt allen Köpfen dieselben vorberechneten Wege. Beim Wechsel auf Xor liegt Adaptive mit 3.959 gemeinsamen Treffern hinter der Prüfung von nur zwei Wegen mit je zwölf Belegen (4.386). Diese Messung sagt wenig darüber aus, ob der nächste Schritt zusätzliche Trainingsarbeit wert ist. Dafür nun 16 frische PT11A-Starts 1321 bis 1336, pt11j6-v1. Stable, Return, Xor und Turn wie in J1–5. Jede Wahl verändert den nächsten Zustand.

## Eine Entscheidung vor dem Zusatzaufwand

Pro Kopf und Runde vier Übungsantworten und je zwei unmittelbare und spätere Kontrollen. Keine Wahlfragen. Überraschung ist der Brier-Fehler des aktuellen Kopfes auf den vier Übungsfällen vor dem Lernen. Ein Durchgang mit dem bisherigen kleinen Kopf ist finanziert. Am so erreichten Stand gibt es drei Wege.

- Diese Runde ohne Zusatzarbeit abschließen.
- R übt ein zweites Mal. Bestehende radiale Beiträge bleiben erhalten.
- G ergänzt ein privates Neuron der Breite 0,8 und trainiert die radialen Beiträge einmal.

Nur die gewählte zusätzliche Arbeit wird ausgeführt. Der Kopf vergleicht den erreichten Stand mit dem gesicherten Stand nach dem ersten Durchgang, sofort auf zwei neuen Punkten und nach vier Runden auf einem anderen Paar. Beide verglichenen Zustände bleiben dafür eingefroren. Gewinn ist jeweils der Brier-Fehler ohne Zusatz minus Fehler mit Zusatz. Bei fehlender Arbeit gibt es keinen beobachteten Gewinn. Die beiden Werte zählen gemeinsam als ein Mittel, sobald beide vorliegen. Sämtliche Rückmeldungen treffen nach der jeweiligen Wahl ein.

Je Aktion ist das Gewicht eines früheren Urteils 0,9 hoch Alter geteilt durch (1 + 16 × quadrierte Differenz der Überraschungen). Die jüngste abgeschlossene Runde hat Alter null. Der Kopf schätzt den Vorteil durch die gewichtete Summe geteilt durch (2 + Gewichtssumme). Hinzu kommt 0,01 geteilt durch die Wurzel aus (1 + Gewichtssumme) als Erkundungsbonus. Höchster Rang nach zwölf Nachkommastellen, Gleichstand zuerst R. Solange Aufschub möglich ist, bleiben Zusatzschritte bei nicht positivem Rang oder geringer Überraschung für später übrig. Schwelle ist der Wert an der ganzzahlig abgerundeten Position Anteil der verbleibenden Pausen × Anzahl aller bislang beobachteten Überraschungen einschließlich heute, aufsteigend ab null gezählt.

## Kontrollen

- Adaptive verteilt acht R, acht G und 16 Pausen selbst. Fixed verwendet ab Runde zwei jede gerade Runde abwechselnd R, G. Random mischt dieselben 32 Möglichkeiten pro Start und Kopf. Damit sind Zahl der Trainingsbeispiele, Wiederholungen, Neuronen und logischen radialen Basisberechnungen im Training genau gleich. Prognosen und Speicher können wegen des Wachstumszeitpunkts verschieden teuer sein.
- Flex entscheidet in jeder geraden Runde frei zwischen R und G. Repeat nimmt dann stets R, Grow stets G. Alle drei bezahlen dieselbe Zahl an Beispieldurchgängen. Die radiale Arbeit variiert.
- Base finanziert keine Zusatzarbeit. Always lässt die Wahl zwischen R und G in jeder Runde zu.

Diese Kontingente sind Versuchsbedingungen. Der allgemeine Verteiler akzeptiert zusätzliche Aktionen und andere Kontingente. Eine Finanzierung erzeugt keine Rechte an der gemeinsamen Basis.

## Vorabentscheidung

Prüfungen und Vorteilskriterium wie in der ersten Reihe, getrennt je Lage. Der Zeitpunkt ist allgemein vorteilhaft, wenn Adaptive sowohl Fixed als auch Random in jeder Lage um gemeinsame Treffer und mit mindestens neun von 16 Startsiegen übertrifft. Die freie Art der Zusatzarbeit ist allgemein vorteilhaft, wenn Flex dasselbe gegenüber Repeat und Grow erreicht. Den Wert von mehr Arbeit anhand von Always gegenüber Flex und Flex gegenüber Base analog ausweisen. Die unmittelbaren lokalen Verbesserungen belegen für sich keinen langfristigen Vorteil.

Widerruf bei A ab gesichertem Stand 12. Erstes Beispiel in Runde 18 sowie separat das unmittelbare oder vier Runden später eingegangene Urteil über denselben finanzierten Schritt. Dafür den ersten bezahlten Schritt aus 17 bis 27 wählen, ersatzweise den letzten aus 13 bis 16. Fehlt beides, Runde 18 als Quellrunde für eine Nullkontrolle. Gegen Neutraining vergleichen. Unveränderten gemeinsamen Stand, alle alten Fächer, andere Rolle und zeitliche Reihenfolge wie zuvor fordern. Keine automatische Übernahme.
