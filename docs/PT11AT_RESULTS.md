# PT11AT · Wann lohnt sich der Schutz alter Gewichte?

23. Dezember 2026 · [Vorhaben](https://github.com/Griggelor/VibeWeights/blob/76cbf2d8b94574bc3fcbd8a20f5fe7ca57ed685e/docs/PT11AT_PLAN.md) · [Versuchsaufbau und Wiederaufnahme](COURSE11AT.md) · [Messdaten](evidence/pt11/trust11at/) · [Roadmap](ACTIVE_ROADMAP.md)

**Der Filter aus dem Paper schützt früher Gelerntes zuverlässig in unserem kleinen Decoder. Bei der Aufnahme neuer Fähigkeiten kostet er teils Genauigkeit.** In 32 neuen Folgen blieben gegenüber gleich starker pauschaler Dämpfung 8.366 zusätzliche alte Ketten richtig, während 587 spätere Treffer verloren gingen. Für den Unterricht mit Zugriff auf frühere Köpfe empfiehlt sich die Kombination aus bestätigten Beobachtungen und eigenen Zweischrittprognosen. Die getrennten Versionen bleiben die Referenz.

## 1 · Wie viel bleibt nach zwei weiteren Lernabschnitten?

Die [Arbeit von Massoudi et al.](https://arxiv.org/abs/2612.31817v2) verändert nach dem Lernen den Eingangsanteil eines LoRA-Adapters. Für uns ist die Unterscheidung zwischen häufig früher genutzten und neu benötigten Eingangsrichtungen interessant. Weder der Gast noch der Weltbildkern wurde verändert. Wir wenden die Rechnung auf die Gewichtsänderung eines privaten Decoders an. [Formel und Grenzen](COURSE11AT.md)

Die vier früheren Schüler starteten nach Wiederholung mit 20.889 korrekten alten Anwendungen. Je 21.504 alte und spätere Ketten. Die Spalte Verlust zählt jede zuvor richtig gelöste alte Aufgabe, die danach misslingt. Alle Treffer in dieser Tabelle zählen die wahrscheinlichste Antwort ohne Enthaltung.

| Vorgehen | Alt richtig | Verlust | Später richtig |
| --- | ---: | ---: | ---: |
| Nur neue Aufgaben lernen | 15.063 | 5.844 | 20.065 |
| Pauschal auf dieselbe Änderungsnorm dämpfen | 19.233 | 1.656 | 20.351 |
| CCF mit μ = 0,25 | 18.485 | 2.404 | 20.261 |
| **CCF mit μ = 1** | **20.401** | **488** | **20.368** |
| CCF mit μ = 4 | 20.889 | 0 | 19.346 |
| CCF mit gemischten Eingangsgruppen | 20.444 | 445 | 18.426 |
| Zehntel der Lernrate am Decoder | 20.889 | 0 | 19.467 |
| Zyklisch bestätigte Zeilen wiederholen | 20.887 | 2 | 20.595 |
| **Bestätigte Zeilen und eigene Zweischrittprognosen** | **20.889** | **0** | **20.784** |
| Getrennte Decoderversionen | 20.889 | 0 | 20.877 |

Gegenüber der skalaren Dämpfung gewinnt CCF mit μ = 1 in allen vier Linien auf alten Aufgaben. Auf späteren Aufgaben betragen die Differenzen +25, +90, −138 und +40. Die Erstprüfung ist mit drei gemeinsamen Erfolgen und einem Mittelwertvorteil erfüllt. Auf den sechs seltener kontrollierten alten Welten je Linie erreicht der Filter 4.951 von 5.376, gegenüber 4.380 bei Dämpfung. Bei den ursprünglich geänderten alten Welten sind es 6.540 von 7.168 gegenüber 5.946. Seltenheit und Änderung überlappen sich. Der isolierte Filter kostet auf diesen kleinen Matrizen im lokalen Versuch etwa 45 bis 73 Mikrosekunden je Anwendung.

**[Zusatzkontrollen](https://github.com/Griggelor/VibeWeights/blob/4bf7a6f454a8fa953c4766b6127196dddb3543cd/docs/PT11AT_FOLLOWUP.md).** Entfallen in der gemischten Übung die beiden Traumbeiträge, bleiben 20.448 alte und 20.550 spätere Treffer. Vertauschte Traumziele führen zu 14.123 und 15.489. CCF nach der gemischten Übung erhält die 20.889 alten Treffer und verringert die späteren Treffer um 159 auf 20.625. Die Kombination beider Verfahren erhält damit keine Empfehlung.

Die reine Trefferzahl übersieht hohe Sicherheit bei falschen Ausgaben. Bei 90 Prozent Mindestwahrscheinlichkeit macht die gemischte Übung über beide Hälften 901 sichere Fehler und enthält sich 11.190-mal. Bei den getrennten Decodern sind es 1.242 Fehler und 41 Enthaltungen. Die eigenen Ausgangsdaten enthalten ältere falsche Zuordnungen. Erhalt bedeutet auch, dass diese bestehen bleiben können.

## 2 · 32 zusätzliche Folgen mit vollständigen Eingangsdaten

[Vorab festgelegte Gegenprobe](https://github.com/Griggelor/VibeWeights/blob/09a8ac2462df0b579ee16192c7b6fb82c975eebb/docs/PT11AT_CONFIRM.md) · [Einzelwerte](evidence/pt11/trust11at/confirm.json)

Neue Tabellen und Decoderstarts, je 172.032 Anwendungen pro Hälfte. Jeder Ausgangszustand löste alle alten Aufgaben. Diese Kontrolle trennt die Interferenz im Decoder von den bereits überholten Eingaben der vier ursprünglichen Schüler.

| Vorgehen | Alt richtig | Später richtig | Folgen ohne alten Verlust |
| --- | ---: | ---: | ---: |
| Nur neue Aufgaben | 131.960 | 166.835 | 0 |
| Pauschale Dämpfung | 160.624 | 168.787 | 0 |
| CCF mit μ = 1 | 168.990 | 168.200 | 4 |
| Zyklische Wiederholung | 171.664 | 170.802 | 21 |
| Beobachtungen plus Zweischrittprognosen | 171.918 | 171.595 | 28 |
| Getrennte Versionen | 172.032 | 172.032 | 32 |

**Der Doppelvorteil des Filters bestätigt sich nicht.** Mehr alte Treffer in 32 von 32 Folgen, dabei mindestens gleich viele spätere in 13 von geforderten 24 Folgen. Gegenüber pauschaler Dämpfung sinkt die Zahl verlorener alter Treffer von 11.408 auf 3.042. Wer nachträglich nur eine Gewichtsänderung und repräsentative Eingänge zur Verfügung hat, kann CCF als Kandidaten prüfen. Vor einer Übernahme müssen die neuen Aufgaben separat bestehen.

Die gemischte Übung gewinnt gegenüber zyklischer Wiederholung in 27 von 32 Folgen bei der Summe beider Hälften. Sie verliert trotzdem 114 alte Erfolge. 48 Weltvektoren und ein Decoder kosten 960 Parameter. Drei Decoderversionen kosten 1.728, die ursprünglichen Einzelköpfe zusammen 1.536. Protokolle, Lehrerkopien und Auswahl sind dabei ausgeklammert. Eine Löschung der Originale wäre durch die Messung nicht gedeckt.

## 3 · Welche Wissenslücke soll der Schüler prüfen?

Vier Schüler, vier gleichzeitige Umgebungen und pro Teilversuch 1.024 Rückfragen nach 4.096 regulären Beobachtungen. Die Schüler erleben ungekennzeichnete Wechsel, schrittweise Änderungen und Rückkehr. Die externe Bewertung zählt 65.536 Anwendungen ihrer früher erlernten Methoden je Spalte. Die einzelnen Strategien sammeln im Verlauf unterschiedliche eigene Erfahrungen.

| Wahl der nächsten Prüfung | Permutationen | Auch Doppelbelegungen erlaubt |
| --- | ---: | ---: |
| Zufall | 39.445 | 44.625 |
| Frühere Aktionsbewertung aus PT11AS | 41.634 | 47.390 |
| Älteste Zeile | 41.925 | 47.273 |
| Widerspruch, danach Alter | 47.437 | 46.383 |
| Uneinigkeit im Archiv | 43.651 | 46.284 |
| **Gelernte Fehlerprognose** | **47.685** | **47.555** |
| Dieselbe Prognose ohne automatischen Kopfwechsel | 47.621 | 47.958 |
| Dieselbe Prognose mit bekannter Kontextidentität | 51.818 | 51.255 |

In beiden Gruppen übertrifft die gelernte Wahl die stärkste einfache Vergleichsregel nur in zwei von vier Linien. Das Ziel von drei ist verfehlt. Mit den erlaubten Doppelbelegungen gewinnt der Verzicht auf automatische Wechsel insgesamt 403 Anwendungen. Die informierte Zuordnung bleibt deutlich voraus. Die privaten Archive der gelernten Variante erweitern sich um 46 beziehungsweise 41 Einträge, bei 224 beziehungsweise 163 Wechseln. Ob ein früherer Kopf wirklich zur aktuellen Situation passt, ist weiter offen.

**Dieselbe einzelne Gelegenheit.** Auf Kopien des gelernten Verlaufs erreichen die gewählten Fragen gegenüber der besten einfachen Alternative 141 zusätzliche richtige Anwendungen bei Permutationen und 16 bei erlaubten Doppelbelegungen. Im zweiten Fall trifft die Fehlerprognose zwar 423 veraltete Zeilen gegenüber 318 bei der Altersregel. Unter den intern widerspruchsfreien Tabellen entdeckt sie aber nur 18 gegenüber 76. Die Strategie wählt solche Tabellen auch viel seltener aus, 84 gegenüber 607 Mal. Das spricht dafür, den Anlass zur Kontrolle und die Wirkung eines entdeckten Fehlers getrennt zu lernen.

## 4 · Kann ein selbst zusammengestellter Prüfweg eine Frage sparen?

Auf zwei angebotenen Weltmodellen dienen die gelernten Wege als Bausteine für 41 mögliche Versuche. Eine einzige Rückmeldung am Ende kann klären, welches Modell passt. Die erste Serie ergab 32.349 richtige Ausgaben von 32.768. Ein Teil der Prüfaufgaben begann am Startpunkt des Versuchs. Die aussagekräftigere zweite Serie prüft nur andere Startpunkte.

| Verfahren auf 2.048 neuen Paaren | Treffer von 24.576 | Enthaltungen | Rückmeldungen | Ausgeführte Schritte |
| --- | ---: | ---: | ---: | ---: |
| Eine direkte Operation | 21.497 | 3.079 | 315 | 315 |
| Frühere vier Wege | 23.549 | 1.027 | 880 | 3.026 |
| Eigene Kombinationen | 24.199 | 377 | 1.188 | 2.700 |
| 41 systematisch aufgezählte kurze Wege | 24.356 | 220 | 1.314 | 2.612 |

Alle übrigen Fälle sind Enthaltungen. Die beiden vollständigen Kandidaten und die Garantie, dass einer stimmt, machen sichere Antworten hier leicht. Neue Kombinationen liefern 650 zusätzliche Treffer gegenüber den bisherigen Wegen. Die einfache Aufzählung liefert nochmals 157 mehr und braucht dafür 126 zusätzliche Rückmeldungen. Ein spezifischer Vorteil der erlernten Bausteine für die Versuchsplanung ist damit offen.

## 5 · Wann lohnt sich mehr Rechenzeit?

[Videoauftrag](https://github.com/Griggelor/VibeWeights/actions/runs/51356824628) · [Einzelwerte und Aufrufmasken als Prüfsummen](evidence/pt11/trust11at/checks.json)

17.662 aufeinanderfolgende Prognosefenster aus 216 KTH-Aufnahmen von neun Prüfpersonen. 647 Fenster umfassen einen unabhängig markierten Aktionsbeginn. Angegeben sind mittlere quadratische Fehler über 32 Rasterzellen, gemittelt über vier wiederhergestellte Videonetze. Kleinere Werte sind besser. Die Aufrufgrenze gilt pro Aufnahme. Ungenutzte Rechnung darf verfallen.

| Prognose | Alle Fenster | Markierter Beginn | Tiefe Aufrufe je Linie | Sekunden je Linie |
| --- | ---: | ---: | ---: | ---: |
| Letzte fünf Bilder fortschreiben | 0,008347 | 0,000940 | 0 | 15,33 |
| Periodisch vertiefen | 0,007797 | 0,001060 | 4.336 | 17,17 |
| Bei starker Bewegung vertiefen | **0,006352** | 0,000828 | 1.990 | 16,17 |
| Zwischen fünf und 16 Bildern wählen | 0,007825 | **0,000743** | 0 | 15,42 |
| Zusätzlich Vertiefung wählen | 0,006601 | 0,000769 | 2.852 | 16,62 |

Die reine Bewegungsschwelle gewinnt beim Gesamtfehler in allen vier Linien gegenüber der gemeinsamen Wahl. In Fenstern mit markiertem Beginn gewinnt im Mittel die gelernte Auswahl der beiden günstigen Methoden. Die gemeinsame Wahl fordert bei den markierten Anfängen 71, 40, 53, 64 und 49 Vertiefungen mit einem bis fünf Bildern Vorlauf an, über alle vier Linien zusammen. Das sind 277 von 2.588 möglichen Fällen. Die Messung belegt die zeitliche Lage der aufgerufenen Rechnung. Sie sagt nicht, dass die Schüler den Beginn bewusst vorhergesagt haben.

Die erfassten gemeinsamen Merkmale kosten 15,33 Sekunden pro Durchgang. Für die gemeinsame Wahl kommen rund 0,093 Sekunden Entscheidung und 1,198 Sekunden für den zusätzlichen Eingangsweg und das tiefe Netz hinzu. Vorverarbeitung aller Alternativen ist hierin enthalten. Laden, Videodekodierung und Training sind ausgenommen. Es sind Stapelmessungen. Die vorangehende PT11AS-Auswertung zählte andere Fenster und andere Kosten.

| Zusätzliche Aufnahme | Fenster | Fünf Bilder | Günstige Auswahl | Gemeinsame Wahl |
| --- | ---: | ---: | ---: | ---: |
| vtest | 146 | **0,002830** | 0,003225 | 0,003968 |
| David | 141 | 0,026648 | **0,024940** | 0,028696 |
| Dudek | 216 | 0,013165 | **0,012960** | 0,018138 |
| Faceocc2 | 149 | 0,045418 | 0,039665 | **0,035248** |

Drei neue Aufnahmen und die frühere Kontrollaufnahme ergeben keine durchgehend beste Methode. Ein automatisches Umschalten aller Videoköpfe ist damit nicht begründet.

## 6 · Schutz und Entscheidung

[Vier Wiederherstellungen](https://github.com/Griggelor/VibeWeights/actions/runs/51357707061) · [Nachrechnung](https://github.com/Griggelor/VibeWeights/actions/runs/51358946411) · [Nächster Versuch](ACTIVE_ROADMAP.md)

34.816 frühere Textantworten, vier Kernzustände, die Vorgänger und die bisherigen Spezialisten blieben erhalten. Nach Entfernung der privaten Köpfe sind die alten Antworten weiter verfügbar. Eine fehlerkorrigierende Rückmeldung je Linie wurde entzogen und wiederhergestellt. Die vollständigen vier Erinnerungszustände ließen sich reproduzieren. Keine Gastgewichte übernommen. Kein Wechsel zu PT12.

**Entscheidung für PT11AU.** Zuerst unterscheiden, ob ein Schüler eine unzuverlässige Annahme revidieren oder zu einer früheren Situation zurückkehren sollte. Die Erwägung eines alten Kopfes getrennt von dessen Übernahme prüfen. Aus den eigenen Erfahrungen lernen, welche Korrektur später wichtige Anwendungen verbessert. Bei gemeinsamen Gewichten den verankerten Traum auf längeren Folgen prüfen und CCF als abschaltbare Reparatur für bereits erfolgte Änderungen behalten.
