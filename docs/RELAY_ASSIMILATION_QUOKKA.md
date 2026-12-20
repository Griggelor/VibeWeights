# Matilda Quokka 1 und Gewichtsassimilation in VibeWeights

20. Dezember 2026 · [Roadmap](ACTIVE_ROADMAP.md) · [Fragmentassimilation](FRAGMENT_ASSIMILATION.md) · [Lernraten und Unterricht](CONTINUAL_LEARNING_MINI_AGI.md)

**Entscheidung.** Eine affine Abbildung zwischen vortrainierten Schichtfolgen als möglichen Weg zur Bildung eines neuen Experten aufnehmen. Die erste Probe soll auf unseren kleinen, bereits untersuchten Fragmenten aufbauen. Voraussetzung für den Transferversuch bleibt eine gemessene Kompetenzlücke, die ein Spender zuverlässig schließt. PT06T und das Langzeitlernen behalten Vorrang. Ein 40B-Training ist nicht vorgesehen.

## Quellen und gesicherte Struktur

[Veröffentlichung von Maincode](https://maincode.com/research/matilda-quokka) · [Modellkarte](https://huggingface.co/Maincode/Matilda-Quokka-1-40B/blob/8271ff85d023e3b55ec1607200610ff8739aa233/README.md) · [Herkunft](https://huggingface.co/Maincode/Matilda-Quokka-1-40B/blob/8271ff85d023e3b55ec1607200610ff8739aa233/NOTICE) · [Konfiguration](https://huggingface.co/Maincode/Matilda-Quokka-1-40B/blob/8271ff85d023e3b55ec1607200610ff8739aa233/config.json) · [Implementierung](https://huggingface.co/Maincode/Matilda-Quokka-1-40B/blob/8271ff85d023e3b55ec1607200610ff8739aa233/modeling_quokka.py) · [Externe Tensorstichprobe von Sulat](https://news.sulat.com/2026/12/17/maincode-matilda-quokka/)

Wir haben die Anbieterangaben, die Konfiguration, den veröffentlichten Inferenzcode und eine externe Prüfung von Gewichtsausschnitten verglichen. Bezug ist die [Revision 8271ff85](https://huggingface.co/Maincode/Matilda-Quokka-1-40B/commit/8271ff85d023e3b55ec1607200610ff8739aa233) mit Bildeingabe. Es erfolgte weder eine eigene Rekonstruktion aus den vollständigen Gewichtssätzen noch ein Trainings- oder Inferenzlauf.

| Aussage | Was sie belegt |
|---|---|
| Herkunft | Die NOTICE nennt Qwen3.8-27B und Qwen3.6-27B. Tokenizer und Chatvorlage stammen vom ersten Modell. Maincode nennt ein neues Relay und das Weitertrainieren eines Teils der wiederverwendeten Gewichte. |
| Schnitt | Die Konfiguration nennt 96 Sprachblöcke, Breite 5120 und den nullbasierten Index 43. Der Code transformiert den vollständigen Restzustand nach dem 44. Block. Es folgen 52 weitere Blöcke. |
| Zuordnung zu den Spendern | Die externe Tensorprüfung von Sulat ordnet die Vorderseite den Blöcken 0–43 von Qwen3.8 und die Rückseite den Blöcken 12–63 von Qwen3.6 zu. Sie meldet Übereinstimmung aller geprüften vorderen Normalisierungsgewichte und Änderungen hinten. Diese Stichprobe belegt keinen vollständigen Einfrierplan für alle Trainingsphasen. |
| Umfang | 39,10 Milliarden Sprachparameter und 0,46 Milliarden im Bildteil laut Modellkarte. Von den beiden ursprünglichen Schichtfolgen werden Ausschnitte genutzt. Der überlappende Tiefenbereich 12–43 kommt in beiden Abschnitten mit eigenen Gewichten vor. |
| Relay | Eine affine Transformation pro Token. Die Multiplikation und Addition laufen in FP32, danach geht der Zustand im bisherigen Datentyp weiter. Die Abbildung ersetzt den Zustand an der Naht. Im gezeigten Code gibt es dort keine zusätzliche Residualaddition. |

Die Rechnung für die Brücke lautet `5120 × 5120 + 5120 = 26 219 520` Parameter einschließlich Bias. Das sind 104 878 080 Byte in FP32, etwa 100 MiB und rund 0,067 % der Sprachparameter. Das ist nur die Schnittstelle. Gewichte, Aktivierungen und Zustände der übernommenen Schichten bleiben erforderlich. Die aktuelle Modellkarte nennt insgesamt 79,2 GB Gewichte. Der kleine Anteil des Relay sagt wenig über den gesamten Speicher- oder Trainingsbedarf.

## Was die Ergebnisse erklären können

1. **Ausrichtung.** Maincode beschreibt eine erste direkte Berechnung der Abbildung in geschlossener Form vor dem weiteren Training. Im Code sind Matrix und Bias trainierbare Parameter. Maincode berichtet bereits nach der Anpassung eine Annäherung an das zweite Modell auf zurückgehaltenem Text. Ein Zahlenvergleich mit Identität, ungepaarten Daten und identischem Weitertraining fehlt in den geprüften Quellen. Genaue Kalibrierdaten, Zielfunktion, Regularisierung und spätere Freigabe einzelner Gewichte bleiben offen.
2. **Weiteres Vortraining.** Das verbundene Modell wird unter anderem auf allgemeinem Text, Mathematik und Code weitertrainiert. Für die ersten beiden Stufen zusammen nennt Maincode rund 8800 GPU-Stunden auf MI355X. Ursprüngliches Spendertraining und nachfolgende Chatoptimierung liegen außerhalb dieser Zahl. Die Angabe von 240- bis 580-facher Einsparung beruht auf einer Hochrechnung für ein Training ab Zufallsinitialisierung. Für die Inferenz nennt Maincode etwa den 1,48-fachen Rechenaufwand pro Token gegenüber einem 27B-Spender.
3. **Überwachtes Training.** Geprüfte Lösungswege, mehrheitlich von einem größeren offenen Modell erzeugt, liefern zusätzliche Lerninformation.
4. **Verstärkendes Lernen.** Auf kontrollierbaren Aufgaben mit Ergebnisprüfung steigt der berichtete Mittelwert der 24 Tests nach dem überwachten Training von 83,0 auf 88,1. Dieser Unterschied von 5,1 Punkten ist eine eigene Entwicklungsstufe. Er zeigt, wie stark die Endmessung von den nachgeschalteten Verfahren abhängt.

**Nachrechnung der veröffentlichten Tabelle.** Der einfache Mittelwert der 24 einzelnen, gerundet veröffentlichten Zeilen ergibt für Quokka 88,12, für Qwen3.8-27B 87,09 und für Qwen3.6-27B 85,96. Quokka liegt in 16 Zeilen über beiden und in drei unter beiden, darunter HumanEval+ und MATH-500. Die übrigen fünf liegen dazwischen oder enthalten einen Gleichstand. Das sind Anbieterwerte unter einem gemeinsamen Auswertungsverfahren. Für einzelne Agententests gelten andere Budgets und teils unterschiedliche Zeitgrenzen. Auf HumanEval+ stehen beispielsweise 92,7 den jeweils 95,7 der beiden Spender gegenüber. Die Endwerte messen das Gesamtverfahren. Sie isolieren weder den Beitrag der Brücke noch Schutz vor Vergessen oder den Erwerb eines Weltbildes.

## Wo VibeWeights bereits steht

| Frühere Untersuchung | Befund und Folgerung |
|---|---|
| [A0 mit Qwen3-0.6B-Base](QWEN3_FRAGMENT_A0.md) und [A1](FRAGMENT_CONDITIONING_A1.md) | 15/15 exakte FP32-Vergleiche der ursprünglichen Kette. Ein konditionierter lokaler Kopf löste 16/16 enge Klassifikationsfälle, Zufalls- und Embeddingkontrolle je 11/16. Originaltreue und lokale Klassifikation sind zwei verschiedene Nachweise. |
| [Gelernte Brücke](LEARNED_LATENT_BRIDGE.md) und [empfängerorientierte Anpassung](RECEIVER_AWARE_LATENT_BRIDGE.md) | Laut [Journal](DEVELOPMENT_LOG.md) stieg in dev37 die Trefferzahl von 7/12 auf 8/12. In dev40 blieben nach Verfeinerung 10/12 trotz kleinerem Logitfehler. Beide erreichten die damalige Abnahme nicht. |
| [Empfängerprüfung](FROZEN_RECEIVER_COMPETENCE.md) und [Qwen–Smol](DEVELOPMENT_CONTINUATION_DEV249.md) | Ein schwacher Empfänger kann auch mit korrektem Signal scheitern. Die erste Übertragung Qwen–Smol erzielte 24/48 in beiden Richtungen. Exakte Position, Repräsentation und Art der Anker müssen vorab feststehen. |
| [Bestätigung mit neuen Beispielen](DEVELOPMENT_CONTINUATION_DEV251.md) und [dokumentierter Ausgang](DEVELOPMENT_CONTINUATION_DEV253.md) | Qwen zu Smol gelang bei 47/48 lexikalischen Fällen. Der zusätzliche Belastungstest mit wiederverwendetem Wortschatz ergab 0/16 bei Verneinung. Ein starker Wortschatzeffekt kann die fehlende Anwendung einer Operation verdecken. |

Der neue Ansatz kombiniert zwei Entscheidungen. Wir übertragen den vollständigen Zustand pro Token zwischen kompatiblen Schichten und prüfen einen überlappenden Abschnitt, der zusätzliche Verarbeitungstiefe schafft. Die bisherigen Versuche zum Überbrücken ausgelassener Blöcke und die Übertragung aus gepoolten Endmerkmalen bleiben eigene Kontrollen. Das Konzept einer trainierten Verbindung ist im Projekt schon vorhanden.

## Bedingter Versuch zur Assimilation

**Auslöser.** Eine konkrete Fähigkeit fehlt im Unterricht auch mit den richtigen Informationen und nach überprüfter Partnerwahl. Ein geeigneter Spender löst die Aufgabe samt Gegenproben. Vorab festlegen, ob der Nachkomme neue Kompetenz erhalten oder den Bedarf an mehreren gleichzeitig geladenen Modellen senken soll. Hat bereits eine direkte Korrektur oder ein verfügbarer Experte dieselbe Wirkung zum gleichen oder geringeren Aufwand, diese Lösung als Referenz erhalten.

### 1 · Technische Grenze und Kontrolle der Tiefe

An [A0](QWEN3_FRAGMENT_A0.md) anknüpfen. Die 28 ursprünglichen Blöcke mit Breite 1024 bieten eine kleine Kontrollaufgabe. Eine quadratische affine Verbindung benötigt hier 1 049 600 Parameter oder 4 198 400 Byte in FP32. Eine identische Teilung ohne Lücke und ohne Transformation muss zunächst die Referenzausgabe einschließlich der schrittweisen Erzeugung wiedergeben. Danach eine vorher festgelegte Überlappung desselben Modells mit unveränderten Gewichten ausführen. Die Zusatzblöcke brauchen eigene logische Positionen und eigene Laufzeitzustände.

Erst anschließend zwei kompatible, aber verschieden gelernte Materialstände verbinden. Ihre Fähigkeiten vor dem Schnitt einzeln prüfen. Eine gemeinsame Architektur und derselbe Tokenizer vermindern Fehlerquellen. Vorher Eingabetokens, Vorlage, Positionsbehandlung, Aufmerksamkeitsmaske, Normalisierung, Abmessungen, Datentyp und die Grenzen von Eingabe- und Ausgabeschicht prüfen. Für jeden Abschnitt Herkunft, Revision, Lizenzvermerk und Gewichtsidentität festhalten. Bei wiederholten Schichten die Speicher für Schlüssel und Werte sowie gegebenenfalls rekurrente Zustände getrennt führen. Die verborgenen Repräsentationen zweier Modelle können trotz gleicher Breite unterschiedliche Bedeutungen tragen.

### 2 · Abbildung ohne Antwortvorgaben bestimmen

Eigener Vorschlag für die erste Baseline ist eine regularisierte lineare Ausgleichsrechnung mit Bias. Maincode hat die Details des eigenen Verfahrens in den geprüften Unterlagen nicht angegeben.

- Dieselben neutralen und fachbezogenen Ankertexte in beiden eingefrorenen Eltern ausführen. Für dieselben kausal sichtbaren Tokenpositionen den Ausgang der Vorderseite A und den erwarteten Eingang der Rückseite B erfassen. Keine späteren Tokens oder Lösungen in die Repräsentation aufnehmen. Trainings-, Kalibrierungs- und Abschlussfamilien trennen.
- Für Paare `x, y` die mittlere quadratische Abweichung von `W x + b` zu `y` mit einer Strafe auf die Größe von W minimieren. Mittelwerte und Skalen ausschließlich aus dem Anpassungssatz gewinnen. Zahl unabhängiger Texte, Tokenpositionen, Rang und Kondition ausweisen. Bei knappen Daten eine vorab begrenzte Rangvariante mit gleich großem Kontrolladapter vergleichen.
- Zuerst nur diese Brücke bestimmen. Empfangende Blöcke, vordere Blöcke und soziale Köpfe bleiben fest. Prüfen, ob ein Vorteil auf neuen Fragen und in frei generierten Antworten ohne die entfernten Abschnitte erhalten bleibt. Ein geringerer Fehler im verborgenen Zustand ist eine Diagnose.
- Erst nach diesem Vergleich optional Teile der Rückseite mit kleinem festem Budget anpassen. Dasselbe Zusatztraining jedem relevanten Kontrollaufbau anbieten. Effekte von Überlappung, Ausrichtung, zusätzlichem Unterricht und späterem Kopflernen getrennt angeben.

### 3 · Welche Beobachtung spricht wirklich für die Verbindung?

| Vergleich | Auszuschließende Erklärung |
|---|---|
| Beide Eltern einzeln, Originalkette nach dem Schnitt, stärkster vorhandener Experte | Die Aufgabe war bereits gelöst oder beim Export ging Leistung verloren. |
| Identität, skalenangepasste Zufallsmatrix und vertauschte Anker bei derselben Tiefe | Allein Tiefe, Norm oder zusätzliche Parameter reichen aus. |
| Selbstüberlappung mit einem Elternteil, Fremdüberlappung und Verbindung ohne Überlappung | Wiederholung derselben Verarbeitung erklärt den Befund vollständig. |
| Lokaler Adapter oder direkter Unterricht bei gleichem Datenbudget und eine getrennte Messung bei gleichem Rechenbudget | Ein wesentlich günstigerer Lernweg erzielt denselben Effekt. |
| Bestehende soziale Kooperation ohne Fusion | Das Ziel lässt sich bereits durch Einladung und Austausch erreichen. |
| Entzug und Wiederherstellung jedes übernommenen Abschnitts, der Brücke und später des lokalen Kopfes | Bloße Anwesenheit, die Aufgabenauswahl oder ein einziger Spender tragen das Ergebnis. |

Die Herkunft der Testfälle bleibt von den beteiligten Strategien unabhängig. Neben neuen Formulierungen auch Verneinung, vertauschte Rollen, gleiche Wörter in anderer Reihenfolge, widersprechende Welten, fehlende Voraussetzungen, selektive Korrektur und Widerruf prüfen. Antwort und kausale Begründung getrennt werten. Frühere Kompetenzen nach Neustart wiederholen. Neue positive Fälle, neue Fehler, falsche Enthaltungen und schlechteste Gruppe samt Laufzeit, Speicherbedarf und Trainingsaufwand ausweisen.

### 4 · Selbstständigkeit und soziale Bewährung

Das Kind erhält eine eigene reproduzierbare Identität und unveränderte Eltern als Rückfallmöglichkeit. Ein kalter Prozess darf bei der Prüfung nur die ausdrücklich übernommenen Abschnitte, die Brücke und den dokumentierten eigenen Zustand laden. Vollständige Spendermodelle, Lehrsystem, vorberechnete Zielzustände, fremde Antwortlisten und Zugriffe auf die weggelassenen Schichten bleiben ausgeschlossen. Die interne Brücke transportiert Zustände. Über Teilnahme, Einladung oder Annahme entscheiden weiterhin die lokalen Köpfe.

Erst den isolierten Beitrag prüfen, danach einen neuen Kopf unter kontrollierten Gelegenheiten lernen lassen. In der Population gegen die gleiche Gruppe ohne dieses Kind messen. Die [offene Geburt](OPEN_EVOLUTIONARY_BIRTH_AND_SOCIAL_MATURATION.md) bleibt möglich, auch wenn ein Kind noch keine Aufgabe allein beherrscht. Eine Übernahme als verlässlicher Spezialist setzt unabhängigen Nutzen oder belegte Ressourceneinsparung bei erhaltener Qualität voraus. Ein besserer interner Fehlerwert, zusätzliche Tiefe oder die Summe zweier Modellgrößen reichen dafür nicht.

**Abbruch und Wiederaufnahme.** Bei fehlender Originaltreue, unpassenden Schnittstellen, unzureichendem Spender oder unerlaubter Abhängigkeit den betreffenden Versuch anhalten. Bleibt nach den einfachen Kontrollen kein eigener Vorteil, die negative Messung erhalten und die Lernlinie fortsetzen. Vor einer Vergrößerung reale Spitzen für RAM, Gerätespeicher und Zustände einschließlich Kontext messen. Die [Zielhardware](ASSIMILATION_TARGET_AND_STATUS.md) ist eine eigene Abnahme. Die von Maincode gemeldeten GPU-Stunden liefern dafür keine lokale Laufzeitprognose.
