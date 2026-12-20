# Evidenz und Auswahl der nächsten Lernaufgabe

21. Dezember 2026 · [Versuchsreihe](PT07_09_PLAN.md) · [Roadmap](ACTIVE_ROADMAP.md)

**Die beiden Arbeiten ergänzen sich.** Die erste trennt die Gültigkeit einer Antwort vom Wert der Aufgabe. Die zweite prüft anhand tatsächlicher Lösungsversuche, welche Aufgaben ein bestimmter Lernstand noch braucht. Diese Reihenfolge ist für unsere Population wichtig. Wer Aufgabe, Antwort und Belohnung aus derselben Annahme erzeugt, kann einen gemeinsamen Irrtum verstärken.

## 1. Was als Beleg gelten darf

Thawkar und Kollegen, [What to Trust, What to Learn](https://arxiv.org/html/2612.29446v1), insbesondere Abschnitte 3 bis 6. [Hugging Face](https://huggingface.co/papers/2612.29446).

In den untersuchten Bildaufgaben waren je nach Modell und Bestand 14,5 bis 76,7 Prozent der **falschen Mehrheitsantworten** einstimmig. Der Nenner umfasst ausschließlich falsche Mehrheitsantworten. Ein eingefrorener Detektor liefert vom Löser getrennte positive Belege. Ein übersehenes Objekt beweist dessen Abwesenheit nicht. Die Aufgaben sind deshalb auf positive räumliche Aussagen eingeschränkt. Wo mehrere Antworten durch Befunde gestützt werden, trainiert der Löser die Wahrscheinlichkeit der gesamten zulässigen Menge. Nur 75 von 851 Lehrfragen hatten mehrere gestützte Möglichkeiten. Ein fehlerhafter Detektor kann auch hier einen falschen Lernanreiz erzeugen.

Für die Frageauswahl starten zwei Kopien mit denselben Gewichten, demselben Optimierer und Zufallszustand. Zwei Updates später zählt der Unterschied im Lernertrag auf 64 separaten Bildern. Die Autoren berichten für Qwen3.5-9B über elf Benchmarks einen Anstieg von 75,58 auf 78,61 Prozent. Die separat untersuchten Beiträge der evidenzgebundenen Ziele und des trainierten Fragestellers lassen sich nicht einfach addieren. Auf neuen Proben fällt der Vorteil des Fragestellers kleiner aus. Auf ungesehenen Kombinationen ist dessen Zusatznutzen nicht klar von null zu trennen.

**Folge für VibeWeights.** In PT06S führte derselbe Irrtum in Unterricht und Kontrolle zu 0/4. [PT08B](PT08_CAPACITY_RESULTS.md) prüft nun Herkunftsgruppen, Revisionen, Widerspruch und zeitliche Gültigkeit. Ein deklarierter Herkunftsunterschied ist schwächer als ein unabhängiger Messvorgang. Für eindeutige Schlüssel bleibt widersprüchlicher Unterricht gesperrt. Mehrere korrekte Antworten wären ein eigener Relationstyp. Die [Frageprobe](PT09_QUESTIONS.md) verwendet eine getrennte Beobachtungsinstanz. Sie trainiert noch keinen Fragesteller. Der Informationswert einer Frage ist eine Schätzung, kein nachgewiesener Lerngewinn.

## 2. Wie man Aufgaben dem Kenntnisstand anpasst

Miao und Kollegen, [Training at the Capability Frontier](https://arxiv.org/html/2612.28290v1), insbesondere Abschnitte 3 bis 6. [Hugging Face](https://huggingface.co/papers/2612.28290).

Cirrus-Search-35B baut aus einem lokalen Korpus mit 645 Millionen Dokumenten eine Suchumgebung. Beleggraphen liefern Pfade und Hinweise. Eine schnelle Vorauswahl verwirft triviale Abkürzungen. Die aufwendigere Prüfung kontrolliert Hinweise an Quellen und sucht nach weiteren zulässigen Lösungen. Ein verdeckter Löser zeigt, welche Aufgaben der gegenwärtige Stand tatsächlich lösen kann. Nach dem Lernen werden zuvor ungelöste Fälle erneut geprüft.

Die Bewertung setzt eine korrekte Antwort voraus. Danach zählen die enthaltenen Belege und der Erhalt bereits erschließbarer Aussagen bei der Kontextverdichtung. Die interne Genauigkeit stieg nach überwachtem Unterricht von 46,8 über 69,6 auf 73,1 Prozent nach zwei RL-Runden. Die zweite Runde änderte unter anderem die Zahl der Lösungsversuche und die Altersgrenze für Trainingsdaten. Der Unterschied lässt sich keiner einzelnen Maßnahme zuschreiben. Der Bericht weist auch Schwächen bei Mehrfachantworten und anderen Sprachen aus.

**Folge für VibeWeights.** Als erste lokale Quelle genügt ein kleiner Bestand expliziter PT08-Beziehungen mit Versionen. Beim Entwurf einer neuen Aufgabe werden Belegpfad und Lösung vom Fragetext getrennt gehalten. Einen einzelnen direkten Treffer, eine mehrdeutige Kette und eine überholte Quelle als getrennte Kontrollfälle vorsehen. PT08B markiert bereits abhängige Schlüsse nach Korrekturen. Der jetzige PT09-Versuch hat weder einen Webindex noch RL oder einen trainierten Aufgabengenerator.

## Nächster entscheidender Versuch

1. Einen synthetischen Bestand nach Welt und Mechanismus in Unterricht, wechselnde Entwicklungsproben und versiegelte Abschlussfälle trennen. Alle Ableitungen einer Quelle in derselben Teilmenge halten.
2. Beim Lernenden eine konkrete Lücke feststellen. Aus demselben gültigen Beleggraphen mehrere Aufgaben erzeugen. Lösungen und Herkunftskennungen vor dem Löser verbergen. Mehrdeutige, widerrufene und über triviale Hinweise lösbare Fälle getrennt ausweisen.
3. Identische Kopien mit gleich vielen Beobachtungen vergleichen. Feste Wiederholung, Fachwechsel, erste trennende Frage und adaptive Auswahl erhalten dasselbe Gesamtbudget einschließlich Vorauswahl. Auch Ablehnungen und unnötige Beobachtungen zählen.
4. Eine Strategie nur bei besserem Transfer auf frische Aufgaben belohnen. Gemeinsam falsche Quellen, verlorene seltene Fähigkeiten und unbelegte Sicherheit separat prüfen. Bei unlösbarer Beweislage ist eine begründete Enthaltung das gewünschte Verhalten.
5. Die externe Prüfung erst nach Festlegung der Auswahl öffnen. Keine fiktive Quelle in reale Bestände übernehmen. Aus diesen Arbeiten folgt weder ein Anlass für ein zusätzliches Großmodell noch für eine pauschale Veränderung aller Lernraten.
