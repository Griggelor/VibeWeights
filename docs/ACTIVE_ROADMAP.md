# VibeWeights · Entwicklungsroadmap

20. Dezember 2026 · Forschungszweig · [Aktueller Stand PT02](PT02_RESULTS.md) · [Entscheidungsgrundlage und Prüfplan](LEARNING_DECISION_08.md) · [Bisherige Messungen](HANDOFF_DIAGNOSIS07.md) · [Chronik](ROADMAP_HISTORY_PT01.md)

**Jetzt hat parametrisches Lernen aus bestätigten Gesprächsinhalten Vorrang.** Ein unabhängig gespeicherter Nachkomme soll eine neue Regel nach einem Neustart ohne Gespräch, Journal oder Lehrer auf neue Fälle anwenden. Ändert sich nur die Welt, muss sich bei entgegengesetzten Regeln die Antwort ändern. Wo die Regel nicht gilt, soll er sich enthalten.

## Stand nach PT02

**Schritt 1 endet mit STOP_SCOPE.** Auf den neuen Fällen funktionieren ausgewählte Regel, erneutes Laden, Korrektur und Widerruf in beiden Familien vollständig. Im Gespräch mit beiden Regeln gelingen zusammen 4/8 Paare. Bei fremder Welt und ungeregeltem Merkmal nennt Phi in beiden Familien eine Klasse. Die [Auswertung](PT02_RESULTS.md) trennt diese inhaltlichen Fehler von den Formatfehlern der ersten Runde. [Gewichtsvergleich](PT02_COMPARISON.md) implementiert und an kleinen künstlichen Tensoren getestet. Null Lernschritte an Phi. Alle späteren Prüfgruppen bleiben geschlossen.

## Warum diese Reihenfolge?

Phi löst mit der passenden Regel 8/8 Anwendungen. Sein trainierter Nachkomme erreicht schon bei den wortgleichen Übungen nur 4/8 und verliert alle sechs korrekten Enthaltungen. Bei den 16 deutschen Fragen mit Gesprächsinhalt löst keines der beiden anderen Modelle einen zusätzlichen Fall gegenüber Phi. Das spricht dafür, den Erwerb der Regel unter kontrollierten Bedingungen zu prüfen. Aus den kleinen Versuchen lässt sich keine allgemeine Leistungsgrenze von Phi ableiten.

## Reihenfolge und Entscheidungen

Jeder Schritt setzt den vorherigen voraus. Die Grenzwerte von PT02 bleiben für den gescheiterten Lauf verbindlich. Ein Folgeversuch benötigt neue Fälle und eine vorab festgelegte Prüfung.

| Schritt | Liefergegenstand | Weiter, wenn … | Bei Fehlschlag |
|---|---|---|---|
| **1 · Verstehen prüfen** | Zwei neue Aufgabenfamilien aus fiktiven Dialogen. Phi, unveränderte Kopie und gezielt ausgewählter aktueller Journaleintrag. | Mit passender Regel je Familie 4/4 vollständige Gegenpaare und 5/5 Kontrollen. Korrektur und Widerruf wirken im richtigen Geltungsbereich. | Fehler zwischen Gespräch, Auswahl und Anwendung lokalisieren. Kein Training auf ungeklärten Beispielen. |
| **2 · Erwerb nachweisen** | Ein festgelegter Lernvergleich bei gleichem Budget. Prüfung am genauen Übungswortlaut ohne Abruf. | Der Kandidat löst je Familie alle vier Übungspaare frei und behält die fünf unabhängigen Kontrollen. | Hier stoppen. Keine Optimiererserie und keine Auswertung der zurückgehaltenen Fälle. |
| **3 · Übertragung prüfen** | Neue Objekte und Formulierungen, danach einmalige Kalibrierung und Abschlussprüfung mit festem Kandidaten. | Je Familie und Stufe mindestens 3/4 vollständige Paare, mindestens zwei neue Paartreffer, kein Verlust und 5/5 Kontrollen. Exakte Wiederholung nach Neustart. | Gute Übung bei schlechtem Transfer als Überanpassung dokumentieren. Unbenutzte Stufen geschlossen halten. |
| **4 · Korrigierbarkeit prüfen** | Neue unabhängige Dialoge. Eine Regel korrigieren, eine widerrufen, andere Welten und bisherige Fähigkeiten erneut abfragen. | Alter Wert wird nicht mehr als gültig ausgegeben. Korrektur, Enthaltung und unveränderte Nebenfähigkeiten bestehen auch nach Neustart und in einer unabhängigen Wiederholung. | Keine dauerhafte Übernahme des Nachkommen. Letzten geprüften Stand und Journal erhalten. |

**Ein vollständiges Paar zählt nur bei zwei richtigen Antworten.** Derselbe Gegenstand trägt dasselbe Merkmal. Die beiden Fragen unterscheiden sich allein in der Weltkennung. Innerhalb jeder Welt kommen beide Zielklassen gleich häufig vor. Ein fixer Tipp je Thema oder je Welt kann den Versuch so nicht bestehen.

## Was bis dahin ruht

- **Direkte Gewichtsassimilation.** Wieder aufnehmen, wenn eine konkret fehlende Fähigkeit den Lernversuch blockiert und ein verfügbares Quellmodell genau diese Fähigkeit auf denselben neuen Fällen verlässlich zeigt. Der entscheidende Vergleich entfernt das vollständige Quellmodell und prüft, welchen Nutzen die übernommenen Gewichte selbst liefern.
- **Zusammenarbeit weiterer Modelle.** Kein paralleles Projekt für die gemeinsame Antwortwahl oder gegenseitiges Anlernen. Ein neuer Versuch braucht wiederholbare, exklusive Treffer bei inhaltlichen Fragen und eine Möglichkeit, den Nutzen des Beitrags in der bestehenden Population zu messen.
- **Breitere Optimierung, weitere Generationen, Recherche und Exploration.** Diese Ziele bleiben auf der [langfristigen Roadmap](VISION_ARCHITEKTUR_v05.md). Ihr nächster Anschluss hängt von einem belastbaren Lernerfolg ab.

## Nächster Arbeitsauftrag

**Nächster Versuch innerhalb von Schritt 1.** Mit frischen Objekten beide Reihenfolgen derselben zwei bestätigten Regeln kreuzen. Im selben Versuch die zuständige Regel aus dem Gespräch anhand der Welt und des Merkmals auswählen. Die Auswahl vor der Antwort protokollieren und gegen das wiedergeöffnete Journal prüfen. Welt und Zeichen aus dem Fragetext gewinnen. Weder Sollklasse noch versteckte Prüfkennung an die Auswahl übergeben. Vollständigen Dialog, kontrollierte Auswahl und handgeprüfte Einzelregel bei sonst gleicher Frage getrennt messen. Falsche oder fehlende Zuordnung, korrekte Zuordnung bei falscher Anwendung und falsche Behauptung ohne Beleg getrennt zählen.

Vorab die aktive Verarbeitungskette und ihre Kontrollen festlegen. Pro Familie und Reihenfolge vier vollständige Paare und alle fünf Kontrollen, korrekte Revision und identische Wiederholung nach Neustart verlangen. Der PT02-Stopp bleibt bestehen. Erst nach einer bestandenen unabhängigen Vorprüfung den vorbereiteten Lernvergleich an die dann festgeschriebenen Materialien anbinden und die unveränderte Übungsreferenz prüfen. Keine dritte Formulierungsvariante der bisherigen Gegenprobe, kein Modellwechsel und keine neue Serie von Lernraten.

Die [Populationsarchitektur](POPULATION_FIRST_LEARNING_ARCHITECTURE.md) bleibt erhalten. Der isolierte Versuch prüft eine Teilfähigkeit. Die eigenständige Gewinnung einer Regel aus einem freien Gespräch, der dauerhafte Transfer und der Nutzen für die Population brauchen eigene Nachweise.
