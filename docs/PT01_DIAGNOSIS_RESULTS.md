# Wo der Phi-Nachkomme scheitert

**Der Fehler ist bereits bei exakt den geübten Fragen sichtbar.** Der Nachkomme gibt für vier Schals jeweils linen und für vier Lampen jeweils oil aus. Er erreicht so 4/8. Das Austauschen von Namen und Satzvorlage ändert keine dieser Entscheidungen. Beide Klassen pro Familie waren ausgewogen vertreten. Die richtige Gegenklasse liegt beim ersten Token der vier falschen Übungsantworten jeweils auf Rang zwei.

[Versuchsplan](PT01_DIAGNOSIS_PLAN.md) · [Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/50547429235) · [Ausgangsmodell](evidence/round07/pt01-diagnose-parent/) · [Nachkomme](evidence/round07/pt01-diagnose-child/) · [Ursprünglicher Fit](NATIVE_PT01_RESULTS.md)

## Kontrast bei identischer Welt und identischem Merkmal

Jede Zeile enthält dieselben acht Kombinationen aus Welt und Zeichen. Die zwei Zwischenstufen kreuzen die Namen und Vorlagen aus Übung und Entwicklung. Der Prüfer liest die Sollwerte separat. Die beiden Kontrollanker Madrid und sechs sind je Modell nur einmal enthalten.

| Bedingung | Phi frei | Nachkomme frei | Phi bei Wahl nur zwischen zwei Klassen | Nachkomme bei Wahl nur zwischen zwei Klassen |
|---|---:|---:|---:|---:|
| Unveränderte Übung | 0/8 | 4/8 | 6/8 | 4/8 |
| Nur Name gewechselt | 0/8 | 4/8 | 5/8 | 4/8 |
| Nur Vorlage gewechselt | 0/8 | 4/8 | 4/8 | 4/8 |
| Beides gewechselt | 0/8 | 4/8 | 4/8 | 4/8 |
| Enthaltung bei fehlender Evidenz | 6/6 | 0/6 | entfällt | entfällt |
| Zwei Nebenkompetenzen | 2/2 | 1/2 | entfällt | entfällt |

Beide Zustände wurden anhand des vollständigen Modellhashes identifiziert. Alle 40 Generierungen je Modell, die Wahrscheinlichkeiten und die Messwerte des Eingriffs wurden nach frischem Laden exakt wiederholt. Die 16 verschiedenen früheren Entwicklungsantworten je Modell einschließlich der Kontrollen stimmen auf Tokenebene mit PT01 überein. Das Originalmodell antwortet in den 32 Anwendungszeilen ohne Regel 31-mal Unknown und einmal Silk. Ohne die fiktive Regel ist eine Enthaltung sachlich angemessen. Die Null bei freien Zuordnungen misst den fehlenden Zugriff auf die versteckte Regel. Der nachträgliche Zweiklassenvergleich erzwingt dagegen eine Wahl unter Ausschluss aller anderen Ausgaben, auch der Enthaltung. 6/8 bei acht Fällen ist kein Beweis für Regelwissen.

Die freie Antwort ist maßgeblich. Auch wenn man nachträglich nur die beiden Klassentokenfolgen zulässt, erreicht der Nachkomme in jeder Stufe 4/8. Das gilt beim ersten Token, bei der gesamten Antwort einschließlich Endtoken und nach Addition der Wahrscheinlichkeiten für einen großen Anfangsbuchstaben. Die falsche Klassenwahl lässt sich damit nicht auf eine reine Formatabweichung oder den letzten Token reduzieren.

Beispiel Noro in Dorin mit Sonnensymbol. Erwartet ist wool. Für die vollständige Ausgabe linen mit Endtoken erhält man rund 98,70 %, für wool rund 0,66 %. Bei Dovi in Rensa mit Ringsymbol wäre gas richtig. Die entsprechenden Werte sind rund 92,35 % für oil und 7,58 % für gas. Dies sind Modellwahrscheinlichkeiten für exakte Folgen unter den vorgelegten Fragen. Sie sind keine kalibrierten Wahrscheinlichkeiten für die Richtigkeit einer Aussage.

## Was bedeutet die um 82,5 % gesunkene Kreuzentropie?

Die nachträgliche Zerlegung betrachtet die exakten, kleingeschriebenen Trainingsfolgen einschließlich des primären Endtokens. Für jede Frage sei p die Wahrscheinlichkeit der richtigen Folge und q die der jeweils anderen Klasse. Beide Folgen sind disjunkt. Damit ist der Verlust exakt die Summe zweier Anteile.

`−log(p) = −log(p + q) − log(p / (p + q))`

Wir summieren beide Anteile jeweils über acht Fragen und teilen wie beim Fit durch die 18 Zieltoken. Kleinere Werte sind besser. Die unabhängige Berechnung aus den Folgepositionen ergibt für beide Zustände bis auf die letzte Rundungsstelle die ursprüngliche Kreuzentropie. Geringe Rundungsdifferenzen sind kleiner als 0,000001.

| Mittlerer Verlust je Zieltoken | Vorher | Nachher | Änderung |
|---|---:|---:|---:|
| Eine der zwei passenden Wortfolgen erreichen | 3,809682 | 0,001932 | −3,807749 |
| Richtige Wahl innerhalb des Paares | 0,679641 | 0,783574 | +0,103933 |
| Gesamt | 4,489322 | 0,785506 | −3,703816 |

Der gesamte Rückgang lässt sich durch die Konzentration der Ausgabe auf die beiden erlaubten Wörter erklären. Die Wahl zwischen ihnen wird im Mittel schlechter. Die erste Position des korrekten Trainingswortes verbessert sich im Durchschnitt von Rang 129,625 auf Rang 1,5 im gesamten Vokabular. Bei den sechs ungeklärten Kontrollfällen fällt zugleich die mittlere Wahrscheinlichkeit für das erste Token von Unknown von 76,45 % auf rund 2,33 × 10⁻⁴⁷. Für die vollständige Folge einschließlich Endtoken fällt sie von 54,60 % auf rund 2,32 × 10⁻⁴⁷. Das Modell hat eine starke Tendenz zu thematisch passenden Antworten auch dann, wenn die Information dafür fehlt.

Die Wahrscheinlichkeiten basieren auf dem unveränderten Prompt und dem jeweils vorgegebenen Wortpräfix. Die freie Generierung geschieht getrennt von der Auswertung. Der ursprüngliche Lernlauf optimierte das gesamte Vokabular. Die Zerlegung dient ausschließlich der Diagnose.

## Was geschieht an der veränderten Projektion?

An der letzten Eingabeposition vor der ersten Antwort messen wir den Beitrag des gespeicherten Deltas an der MLP-Ausgangsprojektion der Schicht 31. Für den Aktivierungsvektor x wird das tatsächliche gerundete Gewichtsdelta in FP32 mit x multipliziert. Die Kosinusähnlichkeit misst die Richtung dieser lokalen Änderungen. Eins bedeutet gleiche Richtung. Die Werte vergleichen keine vollständigen Modellzustände.

| Verglichene Fälle | Schals | Lampen |
|---|---:|---:|
| Übungsfragen mit entgegengesetzten Zielklassen, je vier Paare | 0,999938 | 0,999947 |
| Entwicklungsfragen mit entgegengesetzten Zielklassen, je vier Paare | 0,999999 | 0,999966 |
| Übung gegen Fälle mit fehlender Evidenz, je zwölf Paare | 0,999008 | 0,999818 |

Zwischen den Familien liegt der Mittelwert über 16 Übungspaare bei 0,956274. Der Eingriff wirkt innerhalb einer Familie fast gleichgerichtet, selbst bei entgegengesetztem Ziel oder erforderlicher Enthaltung. Das passt zur beobachteten Antworttendenz. Die Messung belegt weder identische interne Repräsentationen noch eine einzige Ursache. Geringe orthogonale Anteile, Normen und der ursprüngliche Aktivierungszustand können entscheidend sein. Der Versuch variiert weder Schicht noch Rang, Lernrate oder Trainingsmenge.

## Entscheidung

Der vorab festgelegte Stopp bleibt gültig. Kein neuer Fit, keine Kalibrierung, kein Abschlusstest. Für eine neue Gewichtshypothese vorab zeigen, dass sich bei gegensätzlichen Welten die relative Präferenz der richtigen Klasse umkehrt und auf unabhängigen Negativfällen die Enthaltung erhalten bleibt. Ein konstanter Klassentipp ist dafür eine explizite Vergleichsbedingung. Die Zuordnung zu Welt und Merkmal muss bei festem Namen und gleichem Satzbau getestet werden. Der aktuelle Versuch isoliert Namen und Vorlage, aber keinen isolierten Wechsel der Welt unter ansonsten identischem Wortlaut.
