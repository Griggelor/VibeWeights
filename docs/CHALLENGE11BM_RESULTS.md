# PT11BM · Rückfragen unter wechselnden Bedingungen

[Vorabplan](CHALLENGE11BM_PLAN.md) · [Prüflauf](../scripts/challenge11bm.py) · [Einzelwerte](evidence/pt11/learning11bm/challenge.json) · [Gegenproben](../tests/test_challenge11bm.py)

**Die erste adaptive Regel spart in der festgelegten Mischung 63 von 7.197 Auskünften (0,88 %) gegenüber der stärksten durchgehend eingesetzten Kontrolle.** Sie gewinnt bei sieben von acht gepaarten Starts. Der Vorteil hängt von der Mischung ab. Nur bei gleichzeitigem Wechsel und Kontext war sie insgesamt die günstigste der sechs Regeln. Eine generelle Überlegenheit ist damit widerlegt.

## Vollständige Dialoge

Je Zelle 1.152 Aufgaben, jeweils 384 mit positivem Ergebnis und zwei nötigen Angaben. Gezählt sind alle Auskünfte bis zur korrekten Zahl einschließlich Anlauf. Weniger ist besser. „Hälften“ trennt die kumulative Zählung fest in der Mitte, „Umschalten“ wechselt nach einer erfolglosen Erstfrage im betreffenden Lückenpaar. Bei A–B–A springt die Verteilung nach einem Abschnitt wieder zurück.

| Bedingung | BC | BL | Kumulativ | Hälften | Umschalten | Adaptiv v1 |
|---|---:|---:|---:|---:|---:|---:|
| Stabil | 1.929 | 1.696 | **1.671** | 1.683 | 1.826 | 1.685 |
| A–B–A | 1.929 | **1.768** | 1.837 | 1.860 | 1.824 | 1.773 |
| Kontext | 1.921 | 1.972 | 1.943 | **1.762** | 1.941 | 1.789 |
| Kombination | 1.921 | 1.971 | 1.944 | 1.892 | 1.949 | **1.887** |
| **Primärsumme** | 7.700 | 7.407 | 7.395 | 7.197 | 7.540 | **7.134** |
| Zufall separat | 1.937 | 1.933 | 1.935 | 1.948 | 1.899 | 1.925 |

Einsparung gegenüber Hälften je Start in der Primärsumme 1, 7, 10, 9, 19, 4, 14 und −1, Median 8. Allein bei A–B–A sind es 87 weniger. Ohne diese Bedingung bräuchte die adaptive Regel 24 mehr. Gegenüber BL spart sie 273 Auskünfte, davon 183 im Kontext. Aus den kleinen Unterschieden bei Zufall folgt keine Empfehlung. Acht gepaarte synthetische Sitzungen je Bedingung liefern keine Schätzung für reale Nutzer.

Alle 34.560 Dialoge endeten mit dem richtigen Zahlenwert und der richtigen Darstellung. Kein verfrühter Abschluss, falscher Adressat oder abweichender Lernzähler in den geprüften Aufgaben. Bei identischen Vorgeschichten stimmten die Entscheidungen bis einschließlich der ersten Frage vor der geänderten Rückmeldung überein. Für die Starts 0 und 7 waren die Kosten von BL, Hälften und Umschalten in allen Bedingungen identisch mit separat vorab ausgeführten Kontrollen.

## Was die Regel tatsächlich sieht

Die [Dialogklasse](../src/vibeweights/adaptive11bm.py) kopiert die sichtbaren Fakten vor der Antwort. Erst nach gültiger Auskunft wertet sie aus, ob der Fall abgeschlossen ist. Die zweite erzwungene Angabe in diesen Aufgaben zählt als Kostenpunkt, erzeugt aber keinen weiteren Lernpunkt. Der mathematische Löser bleibt unverändert. Die Kandidaten für Bereichsgrenzen entstehen aus aufeinanderfolgenden Zahlen. Drei vorgegebene Raten und der Vergleich der Abschlussprognosen gewichten die verfügbaren Zähler. Die Messung trennt die einzelnen Beiträge dieser Bausteine nicht.

Der Aufruf lief direkt über die Textdialogklassen unter Linux, Python 3.12.16 und NumPy 2.3.5 mit einem OpenBLAS-Thread. 73,24 CPU-Sekunden zusammen für alle sechs Verfahren. Kein Vergleich der Rechenzeit pro Verfahren. Keine Aussage über Browser, Neustart, Sprachverständnis oder Übertragung auf die Grundgewichte. Die sichtbaren Werte wechseln abschnittsweise, innerhalb eines Abschnitts dürfen Fälle wiederkehren.

Der Autor der Probe kannte die Dialogschnittstelle und BL, hatte vor Festlegung der Prüfung keine Einsicht in die neue Regel. Plan und Skript blieben bei der Erstwertung unverändert. SHA-256 bei LF-Zeilenenden

- Plan `111bc9deb0067325cd1a8db4d0a1fa7bf5e8d385def9b4efa0339791df278f77`
- Skript `d1769c77de4e2fd970cd61fa9690939076634d1f60c1b3ea3be3689d13035817`
- Lernregel `6099f3323028b492155a9ceec73e63dc0914e7099bc4c9b8fdcc082bf9636aad`

## Explorative Gegenproben nach Festlegung der Lernregel

**Sichtbare Messwerte.** In „Messnotiz Plus | 0 1 0“ schließt Achse X den Fall mit 0,5 ab. In „Messnotiz Plus | 0.5 0.5 0.5“ reicht ein Anzeigefehler von 10 % für 0,7. Die feste BC-Regel wählt beide Male die hilfreiche Frage. Die adaptive Regel sieht bei der Wahl nur das gemeinsame Feld Plus. Die Vektoren erreichen den Löser, fehlen aber in der Auswahl. Bei vier Starts und zwölf aufeinanderfolgenden Zuständen je Start erhielten je zwei Kopien desselben Zustands diese Aufgaben. Jedes Paar brauchte drei Auskünfte gegenüber zwei bei BC. Das ist eine vermeidbare Zusatzfrage trotz korrekter Endwerte.

**Geerbte Präferenz.** Schon nach der ersten Messauskunft verschiebt sich der globale Anteil von 50 auf 95 Prozent, unabhängig vom Erfolg. Solange keine Teilung zur Wahl stand, fällt automatisch die gesamte Evidenz auf globale Modelle. Die anschließende Glättung lässt fünf Prozent für Teilungen. Eine veränderte Präferenz allein belegt deshalb keine gelernte Überlegenheit eines Verfahrens. Der Test `test_vector_blind_spot_in_frozen_rule` reproduziert beide Grenzen der ersten Fassung. Alle vier Prüfungen in `test_challenge11bm.py` bestanden, darunter auch die gezielte Falschausgabe eines Wahrheitswerts anstelle der Zahl null. Diese Mutation wurde erkannt.

**Eine stärkere einfache Kontrolle.** Nach der Erstwertung wurde die feste Halbierung mit der bisherigen Abwertung um Faktor 0,85 je Beobachtung der jeweiligen Gruppe kombiniert. Diese Variante braucht 1.700, 1.813, 1.779 und 1.847 Auskünfte, bei Zufall separat 1.932. Ihre Summe von **7.139** liegt nur fünf Auskünfte über 7.134. Adaptiv gewinnt gegen sie bei **vier von acht Starts**. In der Kombination spart die einfache Regel sogar 40 Auskünfte. Das Ergebnis des vorab festgelegten Vergleichs bleibt bestehen. Ein belastbarer praktischer Vorsprung gegenüber dieser nachträglich geprüften Alternative fehlt.

Zum Nachrechnen mit derselben Python-Umgebung wie im Plan

```python
from challenge11bm import Half, OutcomePolicy, SEEDS, CONDITIONS, stream, parameters, complete
params = parameters()
sums = [0]*len(SEEDS)
for c in CONDITIONS:
    costs = []
    for s in SEEDS:
        agent = Half(*params, seed=370991+s)
        agent.groups = {side: OutcomePolicy(.85) for side in (False, True)}
        cost = sum(complete(agent, item, i)[1] for i, (_, _, item) in enumerate(stream(c,s)))
        costs.append(cost)
        if c != 'noise':
            sums[s] += cost
    print(c, sum(costs), costs)
print('structured', sum(sums), sums)
```
