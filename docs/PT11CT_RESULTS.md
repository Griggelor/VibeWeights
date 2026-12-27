# PT11CT bis CV · Was bleibt nach dem Entfernen des Spenders?

**Vier VibeWeights-Köpfe benötigen nach der Übernahme zusammen 2.676.326 Bytes einschließlich Vokabular.** Auf 32 neuen englischen Wörtern mit vorgegebenem Thema erreichen sie 25 Treffer. Die anhand der Fitdaten gewählte Kombination aus MLPs und Einbettungen erreicht 22. Ein einzelner MLP soll bei dieser Aufgabe keine obligatorische Standardschicht werden.

[Messdaten](evidence/pt11/lexical11ct/transfer.json) · [Erster Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52104498312) · [Wiederholung](https://github.com/Griggelor/VibeWeights/actions/runs/52105150939) · [Ausführen](COURSE11CN.md)

## CT · Direkte Gewichtsübernahme

[Plan](PT11CT_PLAN.md) · [Eigene Köpfe](../src/vibeweights/lexical11ct.py) · [Versuchsprogramm](../scripts/consolidate11ct.py)

Für jedes der vier Themen bilden acht Fitwörter zwei normierte Schwerpunktvektoren. Ihre Differenz dient als eigene Leserichtung. Für jede verwendbare Tokenzeile wird das Skalarprodukt des ursprünglichen Einbettungsvektors mit diesen vier Richtungen berechnet. Beim Empfänger bleiben vier FP32-Werte pro Token. Die Rangfolge aller für die gewählte Schreibweise möglichen Zwischenschritte des Byte-Pair-Encoding bleibt erhalten. Der Mittelwert der Tokenwerte liefert je Wort den vorzeichenbehafteten Score. Absolute Beträge bis 10⁻¹⁰ bedeuten Enthaltung. Die Normierung eines Wortvektors verändert das Vorzeichen mathematisch nicht, kann aber zusammen mit Rundung die Enthaltungsschwelle beeinflussen.

| Größe | Messwert |
|---|---:|
| Zeilen im Ausgangstensor | 248.320 |
| Übernommene Token für ASCII-Buchstaben und Leerzeichen | 104.165 |
| Geprüfte Einzelwerte | 416.660 |
| Eigene Kopfgewichte | 1.666.640 Bytes |
| Vokabular, Kennung und Metadaten | 1.009.686 Bytes |
| Maximale relative Abweichung pro Block gegen zweite Berechnung | 3,09 × 10⁻⁸, aufgerundet |
| Vorzeichenwechsel bei der Projektion | 0 |
| Geänderte Wortentscheidungen bei direktem Vergleich und Neustart | 0 von 88 |

Die zweite Rechnung trennt Quantisierungscodes, Skalierung und Offset. Echte Wortprüfungen benutzen zusätzlich den ursprünglichen Zugriff auf einzelne Zeilen. Die [Umgebung](../src/vibeweights/environment.py) transportierte die Antworten aller 88 Wörter. Ihre technische Freigabe prüft dabei lediglich Übereinstimmung mit dem Kopf. Die semantische Prüfung vergleicht separat mit den festgelegten Polen. Nach Entfernen sämtlicher Spenderdateien wurde das komplette Ergebnis der abgelösten Köpfe einschließlich der Schlussversuche reproduziert. Das Paket enthält weder die 2.048-dimensionalen Ausgangsvektoren noch die MLPs. Unabhängige weitere Richtungen können daraus im Allgemeinen nicht rekonstruiert werden. Ein Kompressionsfaktor für das Gesamtmodell wäre irreführend.

## CU · Sind zusätzliche MLPs die bessere Investition?

[Plan](PT11CU_PLAN.md) · [Messverfahren](../scripts/bank11cu.py)

Alle 40 MLPs liefen einzeln mit denselben RMS-normalisierten Eingaben für 88 Wörter. Die drei vollständigen Tensorquellen umfassen 9.882.227.782 Bytes. Die Kandidaten waren die Basis, 40 MLP-Ausgaben und 40 Summen von Eingang und MLP-Ausgabe. Pro Thema entschieden ausschließlich die vier Folds der 32 ursprünglichen Fitwörter. Die 24 Wörter aus CS waren bereits bekannt, die 32 aus CV waren beim ersten Lauf neu.

| Vorgegebenes Thema | Auswahl | Fitprüfung Basis → Auswahl von 8 | Gleichauf an der Spitze | Neue Wörter Basis → Auswahl von 8 |
|---|---|---:|---:|---:|
| Temperatur | MLP 12 | 4 → 7 | 1 | 8 → 6 |
| Geschwindigkeit | MLP 38 | 7 → 8 | 1 | 4 → 5 |
| Größe | Einbettung | 8 → 8 | 22 | 8 → 8 |
| Lautstärke | MLP 0 | 6 → 8 | 3 | 5 → 3 |

| Verfahren | Bekannte 24 | Neue 32 | Neue Wörter besser / schlechter als die Basis |
|---|---:|---:|---:|
| Einbettung und abgelöste Köpfe | 18 | 25 | 0 / 0 |
| Auswahl aus 81 Kandidaten | 14 | 22 | 1 / 4 |
| Gemeinsame Abstimmung | 17 | 25 | 0 / 0 |
| Zeichenmerkmale | 14 + 1 Enthaltung | 20 + 3 Enthaltungen | 3 / 8 |
| Wortidentität | 24 Enthaltungen | 32 Enthaltungen | 7 / 25 |

Auf den neuen Wörtern entschied die Abstimmung in jedem Fall wie die Basis. Der Unterschied zwischen 31 von 32 bei der internen Fitprüfung der Auswahl und 22 von 32 bei der neuen Prüfung ist ein Warnsignal. Acht Fitwörter je Thema tragen die Auswahl aus 81 Möglichkeiten schlecht. Ein nachträglich auf den Prüfdaten gefundener Spitzenwert wäre keine übertragbare Entscheidung. Ein vollständiger Qwen-Decoder liefert kontextabhängige Eingaben, die hier fehlen. Über seinen Nutzen entscheidet dieser Versuch nicht.

## CV · Fortpflanzung von Deutungsfehlern

[Aufgaben und vorab festgelegte Kriterien](PT11CV_PLAN.md) · [Prüfer](../scripts/holdout11cv.py) · [Herkunft des CH-Kopfes](PT11CH_RESULTS.md)

Zwei Wortentscheidungen steuern in jeder synthetischen Aufgabe die Ausgangsannahme und das Vorzeichen einer Zwischenbedingung. Die Verbindung der Themen ist vorgegeben. Ein unabhängiger Prüfer zählt alle acht möglichen Belegungen aus. Der ältere CH-Kopf hat nur eine rückwärts gerichtete Regel, die aus einem archivierten Beispiel manuell zugeordnet wurde. Die Schlussregeln stammen weiterhin aus diesem separaten Versuch.

| Eingabe für CH rückwärts | Von 768 zwingend richtig | Fehlend | Von 2.304 offenen unbegründet beantwortet |
|---|---:|---:|---:|
| Ausgeschaltet | 0 | 768 | 0 |
| Korrekte Wortpole | 768 | 0 | 0 |
| Kompakte R2-Köpfe | 432 | 336 | 288 |
| Themenwahl aus 81 Kandidaten | 356 | 412 | 412 |
| Abstimmung | 432 | 336 | 288 |

Der CH-Kopf enthielt sich bei allen Vorwärtsfragen. Die direkte Regel erreichte mit den kompakten Köpfen in jeder Richtung 432 richtige und 288 unbegründete Aussagen. Mit idealen Wortpolen löste sie alle 1.536 zwingenden Fälle und hielt alle 4.608 offenen Fragen zurück. Die 16 Widerspruchskontrollen wurden blockiert. Ein Vorzeichenfehler bei erzwungenen Fragen ist in diesem Aufbau bereits durch die Aufgabenstruktur ausgeschlossen. Die Zahl der unbegründeten Aussagen ist deshalb wesentlich.

**6.144 Kombinationen beruhen auf nur 32 wiederverwendeten Wortentscheidungen.** Der beobachtete Fehleranstieg begründet den [Folgeversuch zur gezielten Nachfrage](PT11CW_RESULTS.md). Ein Erwerb allgemeiner Logik aus den R2-Parametern ist weiterhin offen.
