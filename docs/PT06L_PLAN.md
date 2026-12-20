# PT06L · Vorabplan für erlernte Formulierungen

20. Dezember 2026 · Basis [PT06](https://github.com/Griggelor/VibeWeights/commit/c2b6996f21870de1e613488c33848a798a4ce913). Die beiden [fehlgeschlagenen Sprachprüfungen](PT06_RESULTS.md) bleiben Entwicklungsdaten. Wir prüfen, was ein lokaler Experte aus bestätigten Bedeutungen selbst ableiten kann. Der feste PT06-Parser bleibt unverändert. Kein Sprachmodellwechsel, kein Eingriff in Phi. Diese Entwicklungsrunde erzeugt kein neues Nutzerpaket.

## Hypothese und Methode

Ein Nutzer zeigt eine unbekannte Formulierung und gibt ihre Bedeutung in einer bereits verständlichen Satzform an. Das ist beaufsichtigtes Lernen. Der Lerner erhält die vollständige typisierte Bedeutung. Er muss aus dem Wortlaut selbst herausfinden, an welcher Position Welt, Gegenstand und gegebenenfalls Ziel stehen. Er darf keine Fakten aus der Demonstration speichern. Bezeichner sind verschiedene deutsche Einzelwörter und kommen im Satz jeweils einmal vor. Lässt sich die Zuordnung nicht eindeutig herstellen, wird kein Sprachbeispiel gelernt.

Die Strukturvariante abstrahiert die drei bzw. zwei belegten Rollen und gewinnt aus Alternativen zu einem gemeinsamen Ausgangssatz lokal austauschbare Teile. Eine neue Kombination benötigt nachweisbare getrennte Änderungen mit gemeinsamer Bedeutungsklasse. Unvereinbare vollständige Lesarten führen zur Enthaltung. Keine Ähnlichkeitssuche als automatische Freigabe. Ein zweiter, linearer Lerner soll dieselbe Aufgabe nur aus erlernten Gewichten und Wortschatz lösen. Die Ergebnisse werden getrennt ausgewiesen. Nur der strukturgeprüfte Weg darf den Dialog betreiben. Der feste PT06-Weg hat Vorrang. Selbst eine erkannte Aussage braucht weiterhin ihr eigenes Ja.

## Unabhängige Messung

Ein getrennter Agent legt vor der ersten Auswertung Unterricht und neue Prüfaufgaben ab, ohne Implementierung oder Ergebnisse zu sehen. Die Entwicklungsseite sieht die Daten erst nach dem ersten Lauf. Der Auswerter bekommt nur die bestätigten Trainingspaare zum Lernen. Kein Testbeispiel dient der Kalibrierung. Die erste Auswertung und alle Fehlschläge bleiben erhalten. Falls nachgebessert wird, ist derselbe Bestand nur noch ein Regressionstest.

- Auf Eingaben mit neuen Namen bei gleicher Konstruktion (transfer) und auf neuen Verknüpfungen nie zusammen gelehrter Teile (combine) wird die exakte Übereinstimmung von Aktion, Relation, Welt, Schlüssel und Wert verlangt. Eine bloß richtige Kategorie oder eine Enthaltung ist kein Treffer.
- Ohne bekannte Ableitung (novel) getrennt messen. Zusätzlich sämtliche gültigen Aufgaben zusammen sowie jede Aktionsklasse ausweisen. Ein Nachweis für neue frei gewählte Sprachformen setzt auch dort mindestens 75 Prozent je Kategorie und insgesamt voraus. Keine pauschale Sprachfreigabe aus der eingeschränkten Aufgabe ableiten.
- Für die engere Lernhypothese vorab mindestens 75 Prozent je Kategorie und insgesamt jeweils auf transfer und combine. Gegenüber dem unveränderten PT06 muss die exakte Trefferzahl steigen. Die Strukturinduktion muss auf combine die reine Ersetzung von Namen übertreffen. Bei falscher ausgegebener Bedeutung oder bei einem unzulässigen Vorschlag keine Freigabe zur automatischen Anwendung.
- Kontrollen sind der bisherige Parser ohne neue Daten, einfache gelernte Satzformen ohne Rekombination, kombinierte gelernte Formen allein, der tatsächliche Dialogweg und das isolierte Gewichtsmodell. Ausgaben nach kaltem Laden prüfen. Umgekehrte Reihenfolge, Entzug, konkurrierende und widersprechende Deutungen sowie kontrafaktische Zieländerung prüfen. Sämtliche Schutzfälle im Dialog müssen bestehen. Für die Gewichtsvariante sind Fehler einschließlich zu häufigen Ratens ein Ergebnis.
- Für die negativen Fälle sowohl unzulässige Deutungen als auch offene Vorschläge und ungewollte Änderungen nach Ja zählen. Die zwei klassischen PT06-Prüfungen bleiben unangetastet. Namenstransfer und Neuverknüpfung sind keine unabhängigen Nachweise allgemeinen Sprachverständnisses.

## Auslieferungsgrenzen

Eine neue Konstruktion ist Wissen des lokalen Sprachprofils und gilt darin über Welten hinweg. Fakten bleiben an ihre Welt gebunden. Die Bestätigung einer Form, ihre tatsächliche Anwendung und das Bestätigen einer dadurch vorgeschlagenen Tatsache sind drei getrennte Handlungen. Die Lerndaten im Experiment sind künstlich. Keine automatische Übernahme von Chatverlauf, Nutzerdaten oder fremden Modellen. Die GitHub-Aktion für Windows-Archive wird auf ausdrückliche Auslösung beschränkt. Keine Änderung von main oder der Produktionspopulation.
