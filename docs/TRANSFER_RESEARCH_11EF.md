# Forschungsabgleich vom 27. Dezember 2026

[Roadmap](ACTIVE_ROADMAP.md) · [Frühere Einordnung](TRANSFER_RESEARCH_11BP.md) · [Ergebnisse der Cale-Versuche](PT11EF_RESULTS.md)

Aus den verfügbaren Hinweisen aus „KI Updates 7“ wurden die Beiträge mit direktem Bezug zu veränderlichen Experten, Selbstprüfung und Gewichtsübernahme anhand der Originalseiten geprüft. Die folgende Auswahl ist keine vollständige Chronik des Chats. Veröffentlichte Ergebnisse der Autoren und unsere Versuche sind voneinander getrennt.

## [Cale](https://github.com/ParkingSoman/Cale_Experimentation/tree/a2c0a5f1e4fbc1ad5eaf836d8ae57fe6aa14ee4d)

Der abgefragte Hauptzweig verweist weiterhin auf den [bereits eingeordneten Stand](CALE_TRANSFER.md). Unsere Messungen verwenden die separat festgelegte [R2-Revision](https://huggingface.co/parkingsoman/Qwen4-35B-A3B-5.9B-Reasoning-Core-MLX/tree/5b39047f897f55256877fd3b2c8127516fe4d198). In [EF](PT11EF_RESULTS.md) sind die Eingangsgewichte selbst eine wichtige Kontrolle. Im ersten Versuch liefern sie öfter die richtige Bezeichnung auf Platz eins als der vollständige erste Block. Auf der dritten Liste bringt die gemeinsame Wahl einen zusätzlichen bestätigten Vorschlag. Das rechtfertigt den gezielten Einsatz als Vorschlagsquelle im Versuch. Wortwissen ist auch nach der von Cale gewählten Auswahl weiterhin messbar. Unsere Daten belegen keine allgemeine Trennung von Logik und Fakten.

## [Skill Lock-In](https://arxiv.org/abs/2612.38463v1)

Zhang und Kollegen untersuchen, wie ein Agent wirkungslose oder schädliche Einträge in seiner Fähigkeitenbibliothek behalten kann. Seltene Nutzung, wohlwollende Rückmeldung und Änderungen der Zuständigkeit erschweren die Bewertung. Ihr Ansatz PAWL lässt Fähigkeiten kontrolliert weg und verwendet Grenzen für wiederholte Auswertungen.

**Übertragbar.** Bei jeder freigegebenen Verbindung die Änderung auf denselben Aufgaben mit und ohne sie prüfen. Die Anzahl tatsächlicher Gelegenheiten zum Einsatz protokollieren. [EF3](PT11EF_RESULTS.md) vergleicht dafür die Entscheidungen, wenn je eine Bestätigung fehlt. [EF4](../scripts/coverage11ef4.py) zeigt konkret, wie die Wahl der Alternativen eine falsche Verbindung verstecken kann. Bei seltenen Aufgaben reicht auch eine unveränderte Gesamtquote nicht als Freigabe. Die jetzigen festen Vergleiche sind keine Implementierung der statistischen Zusicherungen von PAWL. Für neue Aufgabenfamilien getrennte Schätzungen und unabhängige Rückmeldungen prüfen.

## [Live Weights](https://github.com/Aero-by-AI/live-weights/tree/f4f2daaaf722f393582d3c03da2657629b6e644f)

Das Projekt beschreibt einen Einzelfall mit Qwen4. Eine gezielte Veränderung in den Schichten 20 bis 23 änderte die Antwort ohne aktivierten Denkmodus bei sechs von zwölf Formulierungen. Im Denkmodus war die Information bereits zuvor bei allen zwölf Formulierungen zugänglich. Die Autoren berichten bei weiteren Themen auch Verschlechterungen. Dass beide Stände 130 von 134 Mathematikaufgaben lösten, belegt keine allgemeine Nebenwirkungsfreiheit.

**Übertragbar.** Vor einem Gewichtseingriff feststellen, ob die Information schon vorhanden ist. Dann Aktivierung, Entzug, Veränderung und Scheinänderung getrennt prüfen. [EB](PT11EB_RESULTS.md) vergleicht genau aus diesem Grund das erlernte Aufrufen mit dem ständigen Aufrufen desselben Experten. Die neue Messung bestätigt nicht die dortige Schichtwahl. Für VibeWeights bleiben Änderungen auf abnehmbare Einheiten in einer eigenen Arbeitskopie begrenzt. Es wurde keine fremde Prozessumgebung eingebunden.

## [APUS Reflex4-10M](https://huggingface.co/apus-ailab/APUS-Reflex4-10M)

Die Modellbeschreibung unterscheidet einen gesonderten Entscheidungskopf mit kurzer interner Verarbeitung von normaler Textausgabe. Sie gibt dafür eigene Projektionen in den oberen Schichten an. Die Reichweite von zehn Millionen Token betrifft laut Beschreibung spezielle Textaufgaben. Das ist keine Messung für unsere Architektur.

**Übertragbar als Hypothese.** Eine Entscheidung zwischen wenigen vorhandenen Handlungen separat vom sprachlichen Ausformulieren lernen. Für VibeWeights zuerst falsche Zusagen, Enthaltung und tatsächlich benötigte Rückfragen auf denselben Aufgaben messen. Ein neuer großer Kopf oder die Übernahme eines Langkontextsystems ist durch diese Befunde nicht begründet.

Die übrigen Hinweise auf schnellere lokale Inferenz betreffen vor allem die spätere Ausführung auf Zielhardware. Ohne gemessenen Mehrwert der übernommenen Fähigkeit haben sie für die nächste Versuchsentscheidung geringere Priorität.
