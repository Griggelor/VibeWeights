# PT11CZ · Beziehungen in kurzen englischen Texten

## Festlegung vor dem Modellversuch

Kann ein linearer Kopf aus dem ersten eingefrorenen Kontextblock auf neue Beziehungen schließen? Die Gegenhypothese lautet, dass Einbettungen oder lokale Wortfolgen ebenso gut abschneiden. Alle gelernten Varianten erhalten dieselben 128 Lehrbeispiele. Der vollständige Block muss über alle 192 Prüftexte mehr Treffer und höchstens gleich viele unbegründete Behauptungen wie jeder gelernte Vergleich erreichen. In keiner der drei Prüfgruppen darf seine Trefferzahl sinken. Kein nachträglicher Wechsel von Kopf, Schwelle oder Gruppe. Ein ungültiger Merkmalslauf oder ein Unterschied zwischen Textregel und Sollwert bricht den Versuch ab.

Die direkte Regel kennt die Grammatik. Sie zeigt, was sich allein aus dem Text ableiten lässt. Bei Gleichstand mit dieser Regel ist kein Vorteil gegenüber der Regel belegt. Der Versuch gleicht Unterrichtsmenge und Lernverfahren ab. Rechenkosten, unabhängige Autoren, freie Sprache, Entzug und Neustart brauchen getrennte Nachweise. Alle Vorlagen stammen aus demselben Entwurf. Die drei Gruppen sind verbundene Gegenproben und keine unabhängigen Stichproben.

## Aufgabe und Aufteilung

Beispiel mit dem vorgeschriebenen Verzicht auf Satzzeichen

> If Amy calls Ben then Ben will leave and if Amy warns Ben then Ben will not leave Assume Amy calls Ben and Ben warns Amy Check whether Ben will leave

Hier ist die Aussage bestätigt. Tauschen beide Ereignisse im Abschnitt nach „Assume“ die Rollen, ist sie widerlegt. Passen beide Ereignisse, liegt ein Widerspruch vor. Passt keines, bleibt die Frage offen. Die Richtung der beiden Regeln gilt nur vorwärts. Vertauschte Rollen liefern keine Negation. Ein explizites „not“ in der Anfrage vertauscht Bestätigung und Widerlegung. Beide Berichte gelten im selben Szenario. Weitere Annahmen aus Alltagserfahrung sind ausgeschlossen.

Je Thema werden zwei Rollenzuordnungen der Personen, zwei Zuordnungen der positiven Folge zu den Regeln, zwei Vorzeichen der Anfrage und vier Konstellationen passender Ereignisse vollständig gekreuzt. Je 32 Texte enthalten acht Fälle jeder Klasse. Wörter und deren Häufigkeiten sind innerhalb jedes Vierers gleich.

| Teil | Themen | Fälle | Variation |
|---|---|---:|---|
| Unterricht | Abreise, Auftritt, Rennen, Zahlung | 128 | If … then … Assume … Check whether |
| theme | Abstimmung, Flugreise | 64 | bekannte Form, neue Namen, Verben und Folgen |
| wording | dieselben Prüfwelten | 64 | Ereignisse zuerst, Folgen vor Bedingungen mit whenever, neue Anfrageform |
| reversal | beide Prüfthemen | 64 | zweite Bedingung mit umgekehrten Personenrollen, Berichte in umgekehrter Reihenfolge, erste Form |

Der eingefrorene Encoder bekommt einmal nur die deterministisch gemischten Texte. Er muss jeden Text für sich verarbeiten. Kein Anpassen an Chargenstatistiken. Das Vokabular der lokalen Kontrolle aus Wortfolgen der Länge eins bis drei und Zeichenfolgen der Länge drei bis fünf entsteht nur aus Lehrtexten. Alle Köpfe verwenden Längennormierung je Zeile, Zentrierung mit dem Lehrmittel und lineare Ridge-Regression mit Strafgewicht 0,01 auf vier Indikatoren. Bei Spitzengleichstand bis auf 1e-10 enthält sich der Kopf.

## Zählung

`correct`, `wrong` und `abstain` teilen die 192 Fälle disjunkt auf. „Offen“ ist eine eigene inhaltliche Antwort. `unsupported` zählt als Teilmenge der Fehler jede fälschliche Bestätigung oder Widerlegung. `by_class` nennt Treffer in der Reihenfolge bestätigt, widerlegt, offen, widersprüchlich mit je 48 möglichen Treffern. `by_split` gibt Treffer pro Gruppe an. Der Fingerabdruck `pred_sha256` umfasst jede einzelne Entscheidung in der festgelegten Prüfsequenz. Der Datensatzfingerabdruck bindet Reihenfolge, Text, Gruppe und Sollwert. Bei Änderungen ist eine neue Vergleichsbasis nötig.

## Merkmale der R2-Messung

Für jede Folge vorab den Mittelwert aller Positionen und die letzte Position verketten. Basis ist die unveränderte Token-Einbettung. Gegenproben sind der reine Attention-Zweig, der Zustand nach seiner Einspeisung ohne MLP, die Ausführung nur eines feststehenden Experten (lokale R2-ID 253 aus CR) und der **vollständige erste Block** mit Router und gemeinsamem MLP. Die Zustände mit vier Strömen jeweils mit dem publizierten finalen Mischer auf 2.048 Dimensionen abbilden. Bei der Variante mit einem Experten den unveränderten Attention-Zustand und dieselben Einspeisegewichte benutzen. Identische Beispiele und Anordnung bei jeder Auswertung. Der vollständige Block ist der primäre Kandidat. Wiederholung nach Entfernung der Ursprungsdateien und Neustart. Keine Wertung der Rechenkosten als Qualitätsgewinn.
