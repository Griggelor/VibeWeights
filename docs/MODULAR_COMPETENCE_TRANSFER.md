# Modulare, evolutionäre Kompetenzassimilation

**Projektentscheidung vom 26. Dezember 2026 nach PT11BO.** Der Projektinitiator hat die kumulative Entwicklung von Fähigkeiten zum zentralen Forschungsschwerpunkt erklärt. Die vier Stufen unten sind die vereinbarte Richtung. PT11BP ist der vorgeschlagene nächste Versuch. Seine Umsetzung und Abnahme stehen aus.

[Roadmap](ACTIVE_ROADMAP.md) · [Backlog](BACKLOG.md) · [Populationsarchitektur](POPULATION_FIRST_LEARNING_ARCHITECTURE.md) · [Bisherige Assimilationswege](ASSIMILATION_TARGET_AND_STATUS.md)

## Ziel

Viele kleine Lernende sollen parallel unterschiedliche Fähigkeiten erwerben. Eine größere Population soll diese Fähigkeiten kombinieren, einzeln verbessern, austauschen und bei Bedarf wieder entfernen können. Eine neue Generation soll auf den Fähigkeiten ihrer Vorgänger aufbauen. Der Forschungsmaßstab ist, wie viel zusätzlicher Nutzen beim Empfänger nach Wegfall des Spenders und nach weiteren Lernschritten erhalten bleibt.

Zwei Ergebnisse getrennt prüfen. Erstens kann ein Verbund zur Laufzeit passende Spezialisten auswählen. Zweitens könnte ein größeres gemeinsames Modell die Fähigkeiten dauerhaft in seine eigenen Gewichte aufnehmen und ohne separat geladene Spezialisten anwenden. Für diesen zweiten Nachweis die externen Module entfernen und auch neue Aufgaben testen, die mehrere Fähigkeiten gleichzeitig erfordern.

Ein Beispiel für das Langzeitziel wäre ein lokaler Assistent, der ein verbessertes Verständnis von Elektrotechnik übernimmt. Er soll es zusammen mit bereits vorhandener Mathematik und Sprachfähigkeit für eine neue Aufgabe verwenden. Seine persönlichen Arbeitsweisen, privaten Beispiele und übrigen Fähigkeiten sollen erhalten bleiben. Das Beispiel beschreibt eine Anwendung. Welche Spezialisierungen, Gruppengrößen und Kommunikationswege die Population entwickelt, bleibt offen.

## Was PT11BO tatsächlich zeigt

| Beobachtung | Reichweite des Ergebnisses |
|---|---|
| [Einzelner Hörkopf](CAPSULE11BO_RESULTS.md) mit 5.232 Byte statt 28.316 Byte einschließlich Basis | Der Empfänger besitzt bereits exakt dieselbe Basis. Übertragen werden Ausgangsgewichte, Zuständigkeitsneuron und Prüfdaten für das Dateiformat. Der Import braucht keine Lernbeispiele des Senders und kein erneutes Training. |
| [Getrenntes Lernen](SIBLINGS11BO_RESULTS.md) mit 20 Aufteilungen, davon 14 mit übertragenem Kopf | Zwei Nachfolger einer eingefrorenen Basis erhielten verschiedene Lernpaare. Alle 20 Endstände entsprachen bytegenau der gemeinsamen Aufnahme. Beide Seiten teilten Basis, Bildleser und alte Reserve. Die sechs Stimmen wurden mehrfach verwendet und künstlich Bildern zugeordnet. |
| Auf der dritten Stimme 2.906 → 3.307 richtige Antworten von 4.000 | Netto +401. Gleichzeitig gingen 52 richtige Antworten auf den zwei früher erworbenen Stimmen und eine auf den alten Stimmen verloren. Dieselben Fehler traten bei gemeinsamer Aufnahme auf. |
| [Prüfung beim Empfänger](PROTECT11BO_RESULTS.md) mit 450 eigenen Beispielen | Bei zwei Auslosungen sanken die früheren Bruttoverluste von 52 auf 12 und von 29 auf 11. In der zweiten Reihe waren höchstens sieben Verluste zulässig. Dafür brauchte der Empfänger lokal 1.728.000 Byte Merkmale. |
| [Übertragene Lernregeln](PT11BO_RESULTS.md) auf einer zweiten Wortliste | Frühere Entscheidungen halfen bei neuen Vorschlägen. Die zusätzliche Regel wurde von uns entworfen, ihre Gewichte wurden gelernt. Der lokale Filter erreichte 50 Kostenpunkte, mit Unterricht 50,71. Die Regeln setzen einen gesondert kodierten Wortschatz voraus. |

Die Befunde zeigen einen funktionierenden Austausch in einem begrenzten Modell. Sie lassen offen, ob eine Kompetenz über viele Köpfe verteilt ist, ob der Austausch ganzer Gruppen gelingt und ob eine größere Population bei gleichem Aufwand besser arbeitet. Ein autonom erzeugtes Lernverfahren, der Austausch zwischen beliebigen LLMs und eine Einsparung von Vortrainingstokens sind nicht belegt.

## Vier Entwicklungsstufen

| Stufe | Fragestellung und Umsetzung | Entscheidender Nachweis |
|---|---|---|
| **1 · Gleiche Basis** | Getrennt trainierte Spezialisten aufnehmen. Ein vorhandenes Modul gezielt aktualisieren, mit anderen kombinieren und bei Regression zurücksetzen. Danach einzelne und überlappende Gruppen erproben. | Das neue Verhalten wirkt ohne Spender auf unbekannten Fällen. Frühere Fähigkeiten, persönliche Zustände und abhängige Gruppen werden geprüft. Die letzte gültige Fassung ist wiederherstellbar. PT11BO belegt den Teilfall der Aufnahme und Rücknahme einzelner Hörköpfe. |
| **2 · Gemeinsame Abstammung, unterschiedliche Entwicklung** | Nach dem Verzweigen verändern beide Lernenden auch innere Gewichte oder Strukturen. Kompatible Teilräume ermitteln und nötige Anpassungen mit kleinen, getrennten Beispielsätzen lernen. | Vorteile gegenüber erneutem lokalem Lernen, einfachem Adapter und unverändertem Empfänger über mehrere Abstände zum gemeinsamen Vorfahren. Eine unpassende Basis wird im bisherigen Direktimport weiterhin abgelehnt. |
| **3 · Unterschiedliche Architekturen** | Bei einer gemessenen Kompetenzlücke [Fragmente](FRAGMENT_ASSIMILATION.md), [erlernte Verbindungen](RELAY_ASSIMILATION_QUOKKA.md) und Unterricht über beobachtbares Verhalten vergleichen. | Nach Entfernung von Spender, Kontext und Cache eine neue Aufgabe lösen. Gegen gleich teures Nachlernen, vertauschte Verbindungen und einen uninformierten Spender bestehen. Dauerhafter Zugriff auf das Quellmodell wird getrennt als externe Hilfe gemessen. |
| **4 · Autonome evolutionäre Population** | Lernende erkennen Defizite, wählen Quellen und Partner, erzeugen konkurrierende Varianten und entscheiden über Kooperation, Weitergabe oder Ruhenlassen. Auch verbesserte Lernverfahren selbst sollen vererbbar sein. | Über mehrere Generationen mehr erhaltene Fähigkeiten je Ressource als ohne Austausch, bei zufälliger Partnerwahl und mit festem Lernverfahren. Ein frischer Nachfolger profitiert auf neuen Aufgaben. Die aktive Gruppe löst zusätzlich Aufgaben, die kein beteiligter Kopf allein bewältigt. |

Die Stufen ordnen Nachweise. Eine Hypothese aus einer späteren Stufe darf früh und isoliert erprobt werden. Die [offene Entstehung von Experten](OPEN_EVOLUTIONARY_BIRTH_AND_SOCIAL_MATURATION.md), freie Sprache und der [geschützte Weltbildkern](EVOLUTIONARY_WORLD_MODEL.md) bleiben Bestandteil derselben Architektur.

## Was ein einzelnes Upgrade leisten muss

1. **Bedarf belegen.** Am Empfänger unterscheiden, ob Kompetenz fehlt, ein geeigneter Kopf nicht erreicht wird oder die Ausgabe fehlschlägt. Den Beitrag durch gezieltes Abschalten und Austauschen prüfen.
2. **Herkunft festhalten.** Ausgangsbasis, alte und neue Revision, Eltern, Schnittstellen, Abhängigkeiten, erlaubte Verwendung und gemessene Wirkung dokumentieren. Eine Prüfsumme allein belegt keine vertrauenswürdige Herkunft. Auch Gewichte können persönliche Informationen enthalten. Eine Weitergabe an Dritte erfordert eine gesonderte Freigabe.
3. **Auf einer Kopie vergleichen.** Der Empfänger prüft alte, neue und kombinierte Aufgaben. Gegen die vorhandene Version, bloßes Hinzufügen und lokales Nachlernen antreten. Auch verworfene Kandidaten und verschlechterte Einzelantworten zählen.
4. **Gezielt wechseln.** Bei bestandener Prüfung die neue Revision zusammen mit ihren Zuständigkeiten aktivieren. Bei veralteter Ausgangsversion, fehlerhafter Datei, unterbrochener Übernahme oder unklaren Abhängigkeiten bleibt die letzte gültige Version nutzbar.
5. **Nachwirkung kontrollieren.** Nach Neustart, weiteren Fachwechseln und Rücknahme prüfen, welche Antworten tatsächlich vom Upgrade abhängen. Später unabhängig Gelerntes muss erhalten bleiben. Ein vollständiges Zurückspielen des alten Modells genügt dafür nicht.
6. **Skalierung messen.** Übertragene Bytes, aktiven und ausgelagerten Speicher, Reserve, Lern- und Prüfzeit, Energie, Latenz, Auskünfte und Zahl der tatsächlich berechneten Köpfe getrennt erfassen. Bei wachsender Population auch selektives Laden und den Preis der Suche nach dem passenden Kopf prüfen.

## Einstieg für den nächsten Chat

**Arbeitszweig** [research/pt11bo-inquiry](https://github.com/Griggelor/VibeWeights/tree/research/pt11bo-inquiry) · [letzter geprüfter Code 8f67c11c](https://github.com/Griggelor/VibeWeights/commit/8f67c11c296db1e88f2e13267d33997d179be891) · [1.237 Tests und Studio](https://github.com/Griggelor/VibeWeights/actions/runs/52013454318) · [Nachbau](COURSE11BO.md) · [Prüfprotokoll](evidence/pt11/inquiry11bo/verification.json)

Vom aktuellen Stand des Forschungszweigs ausgehen. Vor Beginn auf neuere Änderungen prüfen. Der Kurzstand in der README und die Roadmap verweisen hierher. Das Studio hat weiterhin seinen bisherigen Standard. Die großen Hörversuche benötigen die unveränderten AY-Daten und den BM-Export. Die Anleitung beschreibt die Abhängigkeit vom befristeten CI-Archiv. Ohne Mediendaten können die synthetischen Kontrollen und die Sprachversuche mit den vorhandenen Tabellen laufen.

### PT11BP · Eine vorhandene Fähigkeit ersetzen

**Erste Frage.** Kann ein Empfänger einen besseren Spezialisten übernehmen, wenn die alte Version bereits nützlich ist und nach ihrer Aufnahme weitere Fähigkeiten hinzugekommen sind?

- Den [Geschwisterversuch](../scripts/siblings11bo.py) und die [Empfängerprüfung](../scripts/protect11bo.py) reproduzieren. Vor dem neuen Lauf Prüfmaterial, Hilfebudget, Verlustgrenzen, Abbruchbedingungen und Kostenmaß festlegen. Bekannte Aufnahmen dienen als Entwicklungsvergleich. Eine Bestätigung braucht neue Personen und unabhängige Beobachtungen.
- Auf derselben Basis einen alten Kopf, eine gezielt weitergebildete Version und eine absichtlich schlechtere Variante erzeugen. Einen weiteren unabhängigen Kopf vor dem Update und einen zweiten danach lernen. Die Gruppenzugehörigkeit und Zuständigkeit jeder Revision protokollieren.
- Unveränderten Empfänger, paralleles Hinzufügen, gezielten Ersatz und lokales Nachlernen unter vergleichbaren Bedingungen messen. Auch eine kleinere zufällige Reserve und eine gezielt ausgewählte Reserve mit gleichem Speicher gegen die volle Reserve stellen. Frühere Fälle ohne eigenen Kopf mitprüfen.
- Veraltete Revision, doppelte Lieferung, fremde Basis, defekte Kapsel und Abbruch beim Wechsel injizieren. Nach Neustart gezielt zurücknehmen und mit einem Kontrollverlauf ohne Upgrade vergleichen. Die übrigen eigenen Köpfe, persönliche Daten und den geschützten Kern unabhängig prüfen.
- Als zweiten Nachweis die gleiche Frage im Sprachpfad mit wechselnden, teilweise wiederkehrenden Aufgaben stellen. Tatsächliche spätere Nutzung gegenüber dem lokalen Filter und einer einfachen Häufigkeitsregel messen. Die 48 identischen Nutzungen aus PT11BO sind eine Modellrechnung.

Ein erfolgreicher Dateiaustausch reicht für die Abnahme nicht. Für die spätere Skalierung braucht es nachgewiesenen Zusatznutzen bei begrenzten Nebenverlusten, einen reversiblen Wechsel und einen bezifferten Gesamtaufwand. Ergebnisse und Gegenbeispiele im [Entwicklungsjournal](DEVELOPMENT_LOG.md) fortschreiben.
