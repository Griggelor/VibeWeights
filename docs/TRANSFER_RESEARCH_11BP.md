# Welche aktuellen Ansätze ändern die Versuche?

26. Dezember 2026 · [Roadmap](ACTIVE_ROADMAP.md) · [Austausch und Revisionen](MODULAR_COMPETENCE_TRANSFER.md)

## 1. Den Wert eines eingesetzten Kopfes auf denselben Aufgaben prüfen

[Zhang et al., Skill Lock-In, arXiv 2612.38463](https://arxiv.org/abs/2612.38463) untersucht Bibliotheken von Handlungsanleitungen für Sprachagenten. Seltenheit, veränderte Auswahl und optimistische Rückmeldungen erschweren die Stilllegung schädlicher Fähigkeiten. Die Autoren vergleichen zufällig vorenthaltene Anleitungen mit eingesetzten und verwenden auch bei wiederholter Auswertung gültige Konfidenzgrenzen. Im berichteten Vergleich erkannten sie 16 von 18 schädlichen Anleitungen gegenüber zwei bei einfacher Erfolgszählung. Das ist ein Fremdergebnis zu Anleitungen.

**Konsequenz für VibeWeights.** In [BP](PT11BP_RESULTS.md) beantworten wir identische Aufgaben mit A2, A1 und ohne A. Gezählt werden Aktivierung, Gewinne, Verluste und Änderungen außerhalb der Aktivierungen. [BS](PT11BS_RESULTS.md) bewertet neue Angebote paarweise vor der Annahme. Der kontrollierte Laborfall erlaubt vollständige Gegenrechnungen. Er enthält weder eine Reproduktion von PAWL noch eine fortlaufend gültige statistische Stilllegungsregel. Später bei knappen Auskünften die Kosten zufällig ausgelassener Einsätze, veränderte Partnerwahl und die Wartezeit bis zur Erkennung einer verschlechterten Revision messen. Unzureichende Beobachtung darf keine positive Freigabe ergeben.

## 2. Zuständigkeit als eigene, austauschbare Entscheidung behandeln

Die [Modellkarte von APUS Reflex4-10M](https://huggingface.co/apus-ailab/APUS-Reflex4-10M) beschreibt gezielt trainierte Projektionen in höheren Schichten und einen eigenen Entscheidungskopf mit 64 Millionen Parametern. Die Bezeichnung 10M bezieht sich auf den angebotenen Kontextumfang. Die Zahlen stammen vom Anbieter. Hier wurden weder diese Gewichte noch die darauf zugeschnittene Laufzeit ausgeführt.

**Konsequenz für VibeWeights.** Eine gute Ausgabe kann auf der falschen Aufgabe schaden. [BQ](PT11BQ_RESULTS.md) isoliert den Effekt der Zuständigkeit durch künstliche perfekte Zuordnung. In [BT](PT11BT_RESULTS.md), [BU](PT11BU_RESULTS.md) und [BV](PT11BV_RESULTS.md) prüft ein eigener kleiner, gelernter Distanzfilter, ob das Eingangsmuster zur angelernten Verteilung passt. [BW](PT11BW_RESULTS.md) prüft zusätzlich die Wahl eines anderen berechtigten Kopfes im Verbund. Diese eigenen Verfahren arbeiten auf akustischen Merkmalen, ohne APUS-Code. Eine Entscheidung über Beteiligung, Wissensspeicherung und die eigentliche Ausgabe müssen einzeln prüfbar bleiben.

## 3. Einfluss des Unterrichtsmaterials unabhängig vom Modell bestimmen

[VIDRAFT, Backpropagation-Free Challenge mit EGNIUM](https://huggingface.co/blog/FINAL-Bench/backpropagation-free-challenge-pretrain-an-llm-on) vergleicht eingereichte Datensätze mit einem vom Veranstalter trainierten Modell und verdeckten Aufgaben. Der Veranstalter nennt 142 Sekunden auf einer Server-CPU für zehn Millionen Token. Der Beitrag liefert keine ausreichende Spezifikation, um diesen Trainingsalgorithmus und die zugrunde liegende Modellqualität hier unabhängig nachzubauen. Das Zeitverhältnis zu GPU-Training ist daher kein Richtwert für VibeWeights.

**Konsequenz für VibeWeights.** Bei gleicher Architektur und Zahl zugelassener Beobachtungen den Unterricht variieren. [BV](PT11BV_RESULTS.md) untersucht diese Frage eng begrenzt für die Kalibrierung. Für ein künftiges Sprachcurriculum dieselben Lernenden mit unterschiedlicher Auswahl der Quellen, gleichem Informationsbudget und getrennten Prüfautoren vergleichen. Einfaches lineares Lernen ohne Gradienten dient bereits in [BR](PT11BR_RESULTS.md) als Kontrolle. Es ist kein EGNIUM-Nachbau. Keine Teilnahme oder Veröffentlichung von Trainingsdaten im Wettbewerb.

## Einordnung weiterer Modellmeldungen

Eine neue Quantisierung, ein schnellerer Entwurf beim Dekodieren oder eine größere Kontextgrenze sind für den späteren Betrieb relevant. Für die aktuelle Frage nach dauerhaft übernommenen Fähigkeiten liefern diese Eigenschaften allein keinen Beleg. Für die Auswahl eines weiteren Spenders bleibt der erste Nachweis eine messbare Lücke auf denselben Aufgaben, wie im [Vergleich der Architekturen](PT11BR_RESULTS.md). Für keine dieser drei Quellen wurde Fremdcode oder Modellmaterial ins Repository übernommen.
