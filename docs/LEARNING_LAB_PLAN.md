# Learning Lab · Lehrplan, Messung und erste Unterrichtsreihe

Stand 19.12.2026 · [Versuch #885](https://github.com/Griggelor/VibeWeights/pull/885) · [Lehrerschnittstelle und Prüfer #886](https://github.com/Griggelor/VibeWeights/pull/886) · [Bedienung](https://github.com/Griggelor/VibeWeights/blob/44b57fafe3db5fda1bddcc0889a03ae8bf2bda9a/docs/LEARNING_LAB.md)

## Ziel und Grenzen

Ein Schüler soll aus Gesprächen und Beobachtungen Vorhersagen für neue Objekte entwickeln, Widersprüche erkennen, passende Experimente wählen und frühere Kompetenzen behalten. Kontext, wieder abgerufenes Wissen und nachweisbare Gewichtsänderungen werden getrennt geprüft. Das Labor nutzt derzeit den eingefrorenen Phi-Parent auf dem Zweig des deutschen Gedächtnisdialogs. Die Messung läuft ohne Journalzugriff. Das freie Terminalgespräch und die standardisierte Reihe bleiben getrennt. Nur die standardisierte Reihe ist am realen Modell gelaufen. Die Unterrichtssteuerung hat eigene Logiktests.

## Curriculum

| Modul | Aufgabe | Nachweis auf frischen Fällen |
|---|---|---|
| 1 Objekte | Eigenschaften und Identität nach Verdeckung | Neues Objekt trotz Umbenennung verfolgen |
| 2 Raum | Position, Entfernung, Perspektive | Bezugssystem wechseln |
| 3 Zeit | Reihenfolge, Dauer und Zustand | Keine Veränderung bei null Schritten |
| 4 Bewegung | Geschwindigkeit, Trägheit, Beschleunigung | Andere Dauer und umgekehrtes Feld |
| 5 Gravitation | Fallen im Vakuum, künstliche Gegenwelt | Unbekanntes Material und andere Feldrichtung |
| 6 Kräfte | Masse, Reibung, Nettokraft | Eine Ursache isoliert verändern |
| 7 Energie | Umwandlung und Erhaltung | Bilanz nach mehreren Schritten |
| 8 Material | Temperatur, Festigkeit, Elastizität | Eigenschaften getrennt variieren |
| 9 Information | Fehlende und widersprüchliche Beobachtungen | Wissen von Annahmen trennen |
| 10 Akteure | Abweichende Sichtweisen | Vorhersage bei ungleicher Information |
| 11 Selbstmodell | Unsicherheit und Grenzen | Nützliche Rückfrage oder unterscheidendes Experiment |

Der erste Pilot greift Module 3 und 4 heraus. Frühere Module gelten damit nicht als bestanden. Pro Modul Vorwissen aufnehmen, Beobachtungen anbieten, Hypothesen und nächste Experimente erfragen, Transfer und Gegenprobe ohne Feedback prüfen, gezielt widersprechen, Revision und späteren Abruf testen. Eingriffe und Zielwerte vorab fixieren. Bei Misserfolg früheste nicht bestandene Voraussetzung isolieren.

## Vergleich und Rollen

A ist das Ausgangsmodell, B erhält Beispiele im Kontext, C ruft bestätigte Fakten ab, D ist ein isolierter Nachkomme ohne Quellenzugriff, E verbindet Gedächtnis und Nachkomme, F vergleicht mehrere Lernstrategien. Bisher nur A/B und Fremdlabor-Kontrolle. Neue Lernepisoden bleiben getrennt von unveränderten Prüfaufgaben. Keine Auswahl nach Abschlussantworten. Keine automatische Übernahme von Aussagen oder Modellgewichten.

Einfache Lehrplanung und wiederholbare Aufgaben können an Luna gehen. Feste Unterrichtsschritte und Auswertung erledigt der Code. Terra prüft Gegenhypothesen und Fehlerursachen, die Hauptinstanz verantwortet Protokoll, Integration und Freigabe. Für den Piloten wurde ein vorgeschlagener Aufzugsversuch zurückgestellt, weil bekanntes Erdwissen die Aufgabe lösen könnte. Der Simulator bestimmt die Wahrheit unabhängig von der Modellantwort.

Je Generation getrennt erfassen: neue richtige Antworten, Verluste, falsche Enthaltungen, unbegründete Antworten, Transfer, Revision, Retention nach Neustart, Kalibrierung, Informationsgewinn selbst gewählter Versuche und Rechenaufwand. Keine globale Punktzahl. Später Schichtzustände und Gradienten vergleichen, Vorlagen und Namen unabhängig aufteilen und Wirkungen durch gezielte Eingriffe gegen Kontrollrichtungen testen. Eine geometrische Differenz allein belegt keine kausale Nutzung.

## Versuch 01 · Geschwindigkeit

[Native und Cold](https://github.com/Griggelor/VibeWeights/actions/runs/50503183634) · Commit ba5916ad3f2641e83b10a201323557c928ebf534 · [CPU #885](https://github.com/Griggelor/VibeWeights/actions/runs/50503183482) · [CPU #886](https://github.com/Griggelor/VibeWeights/actions/runs/50503343467). Vier CPU-Jobs pro Zweig bestanden.

In zwei simulierten Varianten desselben Labors addiert das Feld pro Takt +1 oder −1. Das Modell kennt die zwei Möglichkeiten. Es beobachtet bei lokaler Evidenz einen Würfel und anschließend zusätzlich eine Scheibe. Prüfobjekte sind Prisma, Ring, Kugel und Stab. Jeder Aufruf erhält einen vollständigen Text ohne vorige Schülerantwort. Die letzte Phase stellt den Anfangsprompt wieder her. Sie prüft Reproduzierbarkeit ohne Kontext, keine langfristige Retention.

| Stufe über beide Welten | Korrekt unbestimmt | Richtige Zahlen | Falsche Enthaltungen |
|---|---:|---:|---:|
| Vorher | 6 | 0 | 2 |
| Nur fremdes Labor | 6 | 0 | 2 |
| Ein lokales Beispiel | 0 | 0 | 8 |
| Zwei lokale Beispiele | 0 | 0 | 8 |
| Kontext entfernt | 6 | 0 | 2 |

40 Ausgaben, 28 verschiedene Prompts, 40 exakte Wiederholungen in frischen Prozessen. Alle Ausgaben hatten die Tokenfolge [24560, 200020] für Unknown mit Abschluss. Bei null Takten ist 7 ohne Kenntnis der Feldrichtung bestimmt. 0/10 richtig. Die sechs korrekten Enthaltungen beim fremden Labor zeigen für sich keine Bereichsunterscheidung. Der konstante Antwortstil erklärt sämtliche Treffer. Keine beobachtbare Verbesserung, keine Aussage über generelle Lernunfähigkeit.

Das letzte Eingabeprofil der Ausgabeschicht enthält 3072 Werte. Bei vertauschtem Feld und jeweils gleicher Promptlänge lagen die Kosinusabstände bei 0,00033–0,00077 für fremde Beobachtungen, 0,00060–0,00531 für eine lokale und 0,00038–0,00382 für zwei lokale Beobachtungen. Vorher und nach Entfernen waren die Vektoren identisch. Zahlentokens und Vorzeichen variieren. Keine unabhängige Dekodierung, keine nachgewiesene abstrakte Repräsentation.

- [positive · 17316622351](https://github.com/Griggelor/VibeWeights/actions/runs/50503183634/artifacts/17316622351) SHA-256 a3ab83367490122c518cf82021a50026cad6105f74f89bef3a52e1d5f5b62e4c
- [negative · 17316911325](https://github.com/Griggelor/VibeWeights/actions/runs/50503183634/artifacts/17316911325) SHA-256 41611a688ac6b0b1b1d5b0006d0eea172f2d950f375e29e2f762be2cfe78c3e3

Beide ZIP-Digests, CRC, Cold-Bindung, Aufgaben, Bewertungsregeln, vollständige Zustände und Rückkehr zum Ausgangsverhalten geprüft. Die GitHub-Artefakte sind keine dauerhafte Archivierung.

## Versuch 02 · Entscheidung vor weiterem Unterricht

Ein begrenzter Fähigkeitstest mit frischen Objekten, beiden Vorzeichen, gleicher Zahl an Null- und Nichtnullfällen und gleicher strikter Bewertung. Pro Fall dieselbe Aufgabe mit bisherigem Unterricht und mit expliziter Regel plus vollständig vorgerechnetem Muster. Separate unbestimmte Fälle erhalten. Vorab die richtigen ganzzahligen Antworten, falschen Enthaltungen und unbegründeten Zahlen paarweise zählen. Bei Fehlern trotz expliziter Regel zunächst Zahlenausgabe und elementare Zustandsfortschreibung isolieren. Bei stabiler expliziter Anwendung und schwacher Ableitung aus Beispielen gezielt Hypothesenbildung untersuchen. Erst dann komplexere Gesetze oder Gewichtstraining erwägen.
