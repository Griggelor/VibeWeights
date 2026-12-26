# PT11BG2 · Vererbung einer Übungswahl

[Plan](EVOLUTION11BG_PLAN.md) · [Lernverfahren](../src/vibeweights/evolution11bg.py) · [Studie](../scripts/study11bg.py) · [Tests](../tests/test_evolution11bg.py)

**Keine Übernahme.** Nach drei Übergängen lernt die gemeinsam veränderte Übungsbank und Auswahlregel langsamer als die einfache Fehlerwahl. Auch die gleich aufwendige, jedes Mal beim Ursprung gestartete Suche ist im Mittel besser. In keiner der vier frischen Linien wächst der Vorteil gegenüber der Neusuche durchgängig. Bei den fortgeführten Schülern tritt das in einer Linie auf.

## Was wurde übertragen?

Die [BG1](LEARNING11BE_RESULTS.md)-Strategie wurde ausschließlich aus den 32 Entwicklungslinien am eingefrorenen BB-Stand rekonstruiert. Als Start dienen die 15 Koeffizienten zur Bewertung der Zusatzupdates. Drei weitere Koeffizienten bestimmen, welche älteren Beobachtungen für die Fehlerwiederholung infrage kommen. Der Kandidat berücksichtigt dafür das Alter, den Fehler beim ersten Auftreten und die Merkmalsstärke. Die jüngste Beobachtung bleibt zugänglich. Andere Signale einschließlich Reflexion auf dem unveränderten Speicher sind davon unabhängig. Die alte Regel behält auch die Wahlmöglichkeit einer vertauschten Zuordnung aus BG1.

Den Projektzielen entsprechend werden Fachlernen und Methodenübertragung getrennt. ChatGPT gab Aufgaben, Merkmale, Suchalgorithmus, Mutationsskalen und Prüfung vor. Verändert wurden die Auslesegewichte im Unterricht und die übertragenen Koeffizienten durch Mutation und Auswahl. Es entstand kein neues Suchverfahren. Alte und neue Strategie nutzen denselben BG1-Kopf auf neuen Sensormerkmalen. „Fortgeführt“ bedeutet hier 16 frühere Lektionen mit der BG1-Regel auf einem gesonderten linearen Vorfach. Ein Fachwechsel übernimmt nur die Gewichte.

## Alle drei Übergänge

Vier Linien. Je Verfahren und Übergang werden ein Ausgangskandidat und sechs Mutationen auf denselben vier Entwicklungskursen bewertet. Die erste gemeinsame Suche und der erste Neustart sind absichtlich identisch. Erst dann trennt sich die Vererbung vom Neubeginn. Nach Abschluss der Suche werden die Vorzeichen, Symbolzuordnungen und Drehungen der drei zurückgehaltenen Aufgabenfamilien erzeugt. 48 Folgen je Gewichtsstand, davon 16 mit jeder Familie als erstem Fach. Die Tabelle zeigt den mittleren Brier-Fehler im ersten Fach nach 16 Beispielen. Kleinere Werte sind besser.

| Verfahren | Frisch G1 / G2 / G3 | Fortgeführt G1 / G2 / G3 |
|---|---|---|
| Nur Bank | 0,14600 / 0,15274 / 0,14938 | 0,14773 / 0,14682 / 0,14866 |
| Nur Auswahl | 0,14051 / 0,14035 / 0,14067 | 0,13979 / 0,14279 / 0,14186 |
| Gemeinsame Entwicklung | 0,14717 / 0,15355 / 0,15112 | 0,14395 / 0,15266 / 0,14912 |
| Neusuche | 0,14717 / 0,15172 / 0,14529 | 0,14395 / 0,14951 / 0,14510 |

Die gemeinsame Regel in G3 lässt bei frischen Schülern im Mittel 120,44 von 136 möglichen Zugriffen für die Fehlerwiederholung zu. Über 16 Schritte unterscheidet sich die Art des gewählten Signals im Mittel 8,17-mal von BG1. Der Eingriff wirkte. Die Streuung des Brier-Fehlers über die 48 Folgen beträgt 0,04030 bzw. 0,03630. Je zwölf Folgen verwenden dieselbe entwickelte Strategie. Es gibt vier unabhängige Suchlinien.

## Gleiche Schüler, verschiedene Regeln

| Gewichte und Strategie | Brier nach 0 / 1 / 4 / 16 | Gewinn ab 0 | Erstfach nach zwei Wechseln | Verlorene Treffer je 64 |
|---|---|---|---|---|
| Frisch, BG1 | 0,25228 / 0,24254 / 0,20728 / 0,14844 | 0,10384 | 0,29412 | 22,77 |
| Frisch, gemeinsam G3 | 0,25228 / 0,24609 / 0,21338 / 0,15112 | 0,10116 | 0,29273 | 22,50 |
| Frisch, größter Fehler | 0,25228 / 0,24880 / 0,20941 / 0,12923 | 0,12304 | 0,31668 | 22,50 |
| Fortgeführt, BG1 | 0,31460 / 0,28938 / 0,23853 / 0,14566 | 0,16894 | 0,29824 | 24,00 |
| Fortgeführt, gemeinsam G3 | 0,31460 / 0,28698 / 0,23567 / 0,14912 | 0,16549 | 0,29063 | 21,96 |
| Fortgeführt, größter Fehler | 0,31460 / 0,28869 / 0,23786 / 0,13082 | 0,18378 | 0,31594 | 23,02 |

Das Vorfach verschlechtert die Ausgangslage. Der größere Zuwachs der fortgeführten Schüler allein belegt deshalb keinen besseren Transfer. Ohne Zusatzupdate liegt der Fehler nach 16 Beispielen bei 0,15841 / 0,16042, nach zwei Wechseln bei 0,27728 / 0,27505. Diese einfache Kontrolle erhält das Erstfach beim Brier-Maß besser als die schnelle Fehlerwahl. Die zyklische Wiederholung erreicht 0,14901 / 0,14828 und später 0,30860 / 0,30668.

**Lernziel und Erhalt.** Mindestens 75 % Treffer erreichen mit gemeinsamer G3 im ersten Fach 37 von 48 frischen und 36 von 48 fortgeführten Schülern, im Erfolgsfall nach durchschnittlich 10,51 bzw. 10,03 Beispielen an den vier Messpunkten. Die Fehlerwahl erreicht das Ziel in 42 bzw. 43 Folgen nach 10,31 bzw. 10,44 Beispielen. Nach zwei Wechseln fällt G3 im Erstfach von 79,07 auf 53,29 % und von 79,85 auf 54,59 %. Dabei kommen im Mittel 6,00 bzw. 5,79 vorher falsche Antworten hinzu, die jetzt richtig sind.

**Grenze.** Numerische Teilstudie auf gemeinsamen Merkmalen, keine sprachliche oder soziale Evolution. Die Kontrolle verwendet gleich viele Kandidaten und Rechenschritte in derselben Stapelverarbeitung. Der Versuch misst keine isolierten Laufzeitvorteile. Der nächste sinnvolle Vergleich wäre eine Suchbewertung, die den Erhalt nach Wechseln bereits auf Entwicklungsaufgaben berücksichtigt. Dafür neue Prüfaufgaben zurückhalten.

## Nachbau

```bash
export OPENBLAS_NUM_THREADS=1 PYTHONPATH=src:scripts
python -B scripts/study11bg.py
python -B -m unittest discover -s tests -p test_evolution11bg.py -v
```

Python 3.12.16 und NumPy 2.3.5. Pro Suchverfahren 84 Kandidatenbewertungen mit jeweils vier Kursen. CPU für BG1-Neuaufbau 1,270 s, Suche 0,393 s, Abschlussprüfung 1,477 s. Sechs Tests in 3,373 s bestanden, ohne Auslassungen. Zwei neue Prozesse mit Standardvorgabe bzw. einem BLAS-Thread ergaben dieselben berichteten Werte außer der CPU-Zeit. Die Revisionskennungen beziehen sich auf die je Linie auf zehn Dezimalstellen gerundeten, eingefrorenen Regelmatrizen. Die Ausgabe enthält alle Kontrollarme in der Reihenfolge von `names`, die Messpunkte in `steps`, die Wahl je Generation in `winners` und die getrennten Ergebnisse unter `results`.
