# Modulare, evolutionäre Kompetenzassimilation

**Projektentscheidung vom 26. Dezember 2026 nach PT11BO.** Der Projektinitiator hat die kumulative Entwicklung von Fähigkeiten zum zentralen Forschungsschwerpunkt erklärt. Die vier Stufen unten sind die vereinbarte Richtung. Die ersten Ergebnisse zu allen vier Stufen stehen unten. Die Stufen bezeichnen Forschungsnachweise, keine Freigaben.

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

**Forschungsstand PT11BX bis PT11CE.** [Code a319c95c](https://github.com/Griggelor/VibeWeights/commit/a319c95c279431676dd2a811e4f805196ca1b7c1) · [1.334 Tests und Studio](https://github.com/Griggelor/VibeWeights/actions/runs/52023642219) · [Alle acht Versuche](COURSE11BX.md) · [Prüfprotokoll](evidence/pt11/receipt11bx/verification.json) · [Cale und Übertragbarkeit](CALE_TRANSFER.md). Studio und die aktive Population bleiben unverändert.

Der Hinweis des Projektinitiators auf Cale führte zur getrennten Prüfung von Zugriff, Ausgabe und Änderung. [Die Prüfung der Originalmessungen](CALE_CORE_AUDIT.md) belegt keinen wissensfreien Denkkern. [BZ und CA](PT11BZ_RESULTS.md) zeigen, wie trotz schlechtem Abruf ein starkes internes Signal bestehen kann. In [CC bis CE](PT11CC_RESULTS.md) erreichte die Neuzuordnung ganzer Klassen mit zwölf Ankerpaaren und 60 weiteren Beobachtungen 98,90 % über die vier letzten Bedingungen. Einzelne frühere Treffer gingen verloren. [CB](PT11CB_RESULTS.md) löst neue Folgen mit einer vorgegebenen Wiederaufrufschleife. Eine Tabelle erreicht dieselbe Qualität. Die Befunde gelten für kleine synthetische Netze. Es wurde kein Qwen-Modell ausgeführt.

Im Hörversuch verbindet [BX](PT11BX_RESULTS.md) Übernahme, Zuständigkeitsprüfung und Rücknahme. Die gemeinsame Berechnung ist auf der geprüften CPU etwa fünfmal so schnell wie BW. Alle elf angenommenen Änderungen konnten nach weiterem Lernen zurückgenommen werden. In [BY](PT11BY_RESULTS.md) bewahrt eine dichte 513-Byte-Änderung auf vier Bit vor der lokalen Prüfung 212 von 215 zusätzlichen Zieltreffern. Ein vorheriger passender Zustand samt identischem Filter ist Voraussetzung.

**Als Nächstes PT11CF.** Ein einzelnes bekanntes Objekt korrigieren, während andere Objekte mit demselben bisherigen Wert unverändert bleiben. Auch die neuen Nachbarn im Zielwert und widersprechende aktuelle Angaben kontrollieren. Auf bekannten und neuen Formulierungen vor und nach weiteren Korrekturen messen. Mehrere unabhängige Änderungen speichern, selektiv widerrufen und gegen getrennt aufgebauten Kontrollstand prüfen. Eine lokale Ausnahmetabelle, ein vollständiger Lernschritt, eine gezielte Zeilenänderung und der Eingriff in gelernte Richtungen erhalten dieselbe Information. Vorab Kosten, verfügbare Aufsicht, Zieltreffer und tolerierte Bruttoverluste festschreiben. Kein Eingriff in den Weltbildkern.

### Vorherige Runde ab BP

**26. Dezember 2026 · Forschungsstand PT11BP bis PT11BW.** [Code 90e30297](https://github.com/Griggelor/VibeWeights/commit/90e30297c5f05f26edfb33ddd70dc3609c9b238e) · [GitHub-Prüfung](https://github.com/Griggelor/VibeWeights/actions/runs/52020319255) · [Nachbau](COURSE11BP.md) · [Prüfprotokoll](evidence/pt11/upgrade11bp/verification.json). Studio und die aktive Population bleiben unverändert. Alle neuen Messungen sind Laborversuche mit bereits bekannten Daten.

Arbeitszweig [research/pt11bo-inquiry](https://github.com/Griggelor/VibeWeights/tree/research/pt11bo-inquiry). Mit dem neuesten Branchstand einschließlich der Dokumentation fortfahren. Der letzte Code vor dieser Reihe war [PT11BO](COURSE11BO.md).

| Stufe | Was im Labor funktioniert | Was offen bleibt |
|---|---|---|
| 1 · Gleiche Basis | [BP](PT11BP_RESULTS.md) übernahm 23 Upgrades. Bei allen 23 stellte die selektive Rücknahme nach B den richtigen Kontrollstand wieder her. [BW](PT11BW_RESULTS.md) bindet zusätzliche Entscheidungen an die jeweilige Revision und gibt bei Veto einem anderen geeigneten Kopf eine Chance. | BP verfehlt in einer Reihe das Nutzenziel. BW verwendet erzwungene Wechsel auf Kopien. [Weniger Reservetöne](RESERVE11BP_RESULTS.md) reichen nicht aus. |
| 2 · Abweichende Nachfolger | [BQ](PT11BQ_RESULTS.md) ordnet innere Einheiten nach Weiterlernen zu. [BT](PT11BT_RESULTS.md) und [BU](PT11BU_RESULTS.md) verfehlen die Balance aus Schutz und Zielwirkung. [BV](PT11BV_RESULTS.md) erfüllt mit einem getrennten Kalibrierblock alle acht Schutzvergleiche. | Ein gleich ausgestattetes lokales Modell bleibt beim Ziel vorn. Zusätzliche Aufnahmen und Kosten müssen in allen Armen berücksichtigt werden. |
| 3 · Andere Architekturen | [BR](PT11BR_RESULTS.md) erreicht ohne Spender auf 100 Ankern 3.415 von 3.600 Zieltreffern. | Einfacher Unterricht mit zehn Rohausgaben erzielt 3.416 bei weniger Speicher. Keine freie Generierung oder Aufnahme in einen gemeinsamen Sprachmodellkern. |
| 4 · Evolutionärer Austausch | [BS](PT11BS_RESULTS.md) wählt über drei Generationen nützliche Partner. Die Gruppe übertrifft Einzelköpfe bei der gemeinsamen Wertung zweier Eingaben. | Der Vorteil des mitgebrachten Lernsignals verschwindet bei getrennten Lernblöcken. [Sprachunterricht](USAGE11BP_RESULTS.md) reagiert auf Nachfrage, verursacht aber zusätzliche Fehlerkosten. |

[Einordnung aktueller Arbeiten](TRANSFER_RESEARCH_11BP.md) · [Entwicklungsjournal](DEVELOPMENT_LOG.md) · [Backlog](BACKLOG.md)

### Ursprünglicher Auftrag an PT11BP · Eine vorhandene Fähigkeit ersetzen

**Erste Frage.** Kann ein Empfänger einen besseren Spezialisten übernehmen, wenn die alte Version bereits nützlich ist und nach ihrer Aufnahme weitere Fähigkeiten hinzugekommen sind?

- Den [Geschwisterversuch](../scripts/siblings11bo.py) und die [Empfängerprüfung](../scripts/protect11bo.py) reproduzieren. Vor dem neuen Lauf Prüfmaterial, Hilfebudget, Verlustgrenzen, Abbruchbedingungen und Kostenmaß festlegen. Bekannte Aufnahmen dienen als Entwicklungsvergleich. Eine Bestätigung braucht neue Personen und unabhängige Beobachtungen.
- Auf derselben Basis einen alten Kopf, eine gezielt weitergebildete Version und eine absichtlich schlechtere Variante erzeugen. Einen weiteren unabhängigen Kopf vor dem Update und einen zweiten danach lernen. Die Gruppenzugehörigkeit und Zuständigkeit jeder Revision protokollieren.
- Unveränderten Empfänger, paralleles Hinzufügen, gezielten Ersatz und lokales Nachlernen unter vergleichbaren Bedingungen messen. Auch eine kleinere zufällige Reserve und eine gezielt ausgewählte Reserve mit gleichem Speicher gegen die volle Reserve stellen. Frühere Fälle ohne eigenen Kopf mitprüfen.
- Veraltete Revision, doppelte Lieferung, fremde Basis, defekte Kapsel und Abbruch beim Wechsel injizieren. Nach Neustart gezielt zurücknehmen und mit einem Kontrollverlauf ohne Upgrade vergleichen. Die übrigen eigenen Köpfe, persönliche Daten und den geschützten Kern unabhängig prüfen.
- Als zweiten Nachweis die gleiche Frage im Sprachpfad mit wechselnden, teilweise wiederkehrenden Aufgaben stellen. Tatsächliche spätere Nutzung gegenüber dem lokalen Filter und einer einfachen Häufigkeitsregel messen. Die 48 identischen Nutzungen aus PT11BO sind eine Modellrechnung.

Ein erfolgreicher Dateiaustausch reicht für die Abnahme nicht. Für die spätere Skalierung braucht es nachgewiesenen Zusatznutzen bei begrenzten Nebenverlusten, einen reversiblen Wechsel und einen bezifferten Gesamtaufwand. Ergebnisse und Gegenbeispiele im [Entwicklungsjournal](DEVELOPMENT_LOG.md) fortschreiben.
