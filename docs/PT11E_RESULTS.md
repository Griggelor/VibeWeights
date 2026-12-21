# PT11E · Wann dürfen zwei Köpfe voneinander lernen?

21. Dezember 2026 · [Ausgang PT11D](PT11D_RESULTS.md) · [Roadmap](ACTIVE_ROADMAP.md) · [Entwicklungsjournal](DEVELOPMENT_LOG.md)

**Entscheidung für die Vorschule.** Die Köpfe sollen ihre Fragen weiter frei wählen. Eine fremde Antwort darf Anlass für eine eigene Gegenprobe sein. Die kombinierte Prüfung hat in der letzten Reihe 45 Angebotspaare mit 2.160 richtigen Restantworten freigegeben. Sie hat auch 34 Paare blockiert, deren Rest vollständig richtig war. Gegen freie Wahl fehlen 111 bzw. 144 gemeinsame Treffer. Deshalb bleiben die Übernahme fremder Belege und das Schreiben in den Weltbildkern außerhalb des Versuchs gesperrt. Die Zuständigkeit für unbekannte Codes lässt sich in diesen Geschichten dagegen zuverlässig aus gezielt erfragten Beispielen ableiten.

## Was wurde tatsächlich selbst entschieden?

Drei getrennte Reihen mit je 16 neuen Starts. Die Lernenden wählen Gegenproben selbst, vergleichen ihre Ergebnisse und entscheiden über ein Angebot. Sie erhalten dafür festgelegte Auswahlverfahren, zwei vorhandene Köpfe, drei mögliche Koordinatenebenen und eine verlässliche Lehrfunktion für die erfragten Fälle. Die Freigabeprüfungen sind programmiert. Die Schalter werden über Gewichtsänderungen gelernt. Die Unterscheidung ist wichtig für die weitere Entwicklung.

- [Plan E1–4](PT11E_PLAN.md) · [Daten](evidence/pt11/permission11e.json) · [Unterricht](../scripts/lesson11e.py) · [Versuch](../scripts/trial_permission11e.py)
- [Plan E5](PT11E_OFFERS.md) · [Daten](evidence/pt11/offers11e.json) · [Versuch](../scripts/trial_offers11e.py)
- [Plan E6](PT11E_MIXED.md) · [Daten](evidence/pt11/mixed11e.json) · [Versuch](../scripts/trial_mixed11e.py)

Pro Start übernimmt A den vortrainierten Schalter aus PT11A nach 96 Blöcken verteilter Wiederholung. B beginnt mit unabhängigen Zufallsgewichten. Beide haben fünf lokale Ausgabegewichte und vier private Zusatzwerte aus PT11C. Der gemeinsame Kern hat 16 unveränderliche Gewichte. Alle Unterrichtsvarianten eines Starts sind vor der Abschlussprüfung fixiert. Die Prüfung umfasst 256 neue allgemeine Signale und 256 weitere auf der Ebene z = 0. Ein gemeinsamer Treffer erfordert zwei richtige Antworten auf denselben Eingang. Je Welt sind das maximal 8.192 gemeinsame Treffer. Die starke Gewichtung der Ebene ist beabsichtigt. Sie macht Ausnahmen sichtbar, die in einem kontinuierlichen dreidimensionalen Zufallsbestand praktisch nie vorkämen.

Die Vergleichseinheit ist der Start. Welten, Permutationen und Prüfantworten desselben Starts sind gekoppelt. Die Ergebnisse sind beschreibende Vergleiche innerhalb der jeweiligen Reihe. Zwischen den Reihen ändern sich Starts, Aufgaben und teilweise das Verfahren.

## E1 · Eine Regel gezielt angreifen

[Auswahl der Gegenproben](../src/vibeweights/challenge11e.py) · Starts 801–816

Die beiden Köpfe prüfen zunächst 24 gemeinsame Beispiele. Auf genau einer Ebene müssen beide Klassen vorkommen und alle Antworten gleich oder alle entgegengesetzt sein. Der Vorschlag bleibt vorläufig. Als Nächstes sucht die Auswahl auf einem Kreis immer die Richtung mit dem größten Abstand zu den bereits beobachteten Richtungen. Die acht Zusatzfragen werden jeweils auch gelernt. Eine fehlende oder widersprechende Antwort stoppt den Austausch.

Die ersten drei Zahlenspalten zählen Freigaben unter 16 Starts. Die folgenden Spalten zählen einzelne fremde Belege in den simulierten Lernwegen und in den am Ende gewählten Köpfen. Das Veto ignorieren, acht zufällige Gegenproben und acht gezielte Gegenproben haben das gleiche Lehrbudget.

| Welt | Ohne Veto | Zufall | Aktiv | Angebote aktiv | Davon falsch | Nach Nutzenwahl | Davon falsch |
|---|---:|---:|---:|---:|---:|---:|---:|
| Nah | 16 | 16 | 16 | 1.280 | 0 | 560 | 0 |
| Fern | 16 | 16 | 16 | 1.280 | 0 | 640 | 0 |
| Keine Beziehung | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Breite Lücke | 16 | 10 | 0 | 0 | 0 | 0 | 0 |
| Schmale Lücke | 16 | 14 | 16 | 1.280 | 55 | 680 | 26 |
| Innenbereich | 16 | 16 | 16 | 1.280 | 459 | 640 | 233 |

Die breite Ausnahme liegt zwischen zwei Kalibrierungspunkten. Die gezielte Prüfung findet sie 16-mal, die zufällige sechsmal. Eine schmale Ausnahme liegt zwischen den gezielt geprüften Zwischenpunkten. Die dritte Gegenwelt ändert die Antwort im Inneren des Kreises. Alle Gegenproben auf seinem Rand liefern dann dieselbe Antwort wie in der kompatiblen Welt. Eine dichtere Prüfung auf demselben Kreis kann diese Lücke prinzipiell nicht schließen.

## E2 · Hilft mir der fremde Beleg?

[Vergleich der Vorhersagefehler](../src/vibeweights/benefit11e.py) · [Entscheidungskriterien](../src/vibeweights/permission11e.py)

Nach bestätigter Beziehung trainiert jeder Empfänger zwei getrennte Zustände. Der erste wiederholt zwei eigene Beispiele pro Runde. Der zweite lernt an diesen Stellen zwei Antworten des Partners. Der erste wählt für beide die nächsten Fragen. Von fremden Antworten beeinflusste Gewichte können also nicht die eigenen Prüfaufgaben des Vergleichs festlegen. Jede Vorhersage wird vor der neuen Lehrantwort abgegeben. Nach 20 Runden entscheidet der Empfänger anhand der letzten drei Runden. Mindestens zwei müssen für die Partnerhilfe sprechen und der mittlere quadratische Fehler muss insgesamt um mehr als 0,001 sinken.

| Welt | Eigene Wiederholung | Mit Partner | Nutzenwahl | Freie Wahl | A wählt Partner | B wählt Partner |
|---|---:|---:|---:|---:|---:|---:|
| Nah | 7.860 | 7.865 | 7.856 | 7.815 | 8 | 6 |
| Fern | 7.841 | 7.867 | 7.841 | 7.869 | 8 | 8 |

Die Wahl gewinnt gegenüber eigener Wiederholung in beiden Welten nur je vier Starts. In der fernen Welt ist der Gesamtsaldo null. Im Innenbereich bleiben nach der Wahl 233 von 640 übernommenen Belegen falsch, rund 36,4 %. Vorher waren es 459 von 1.280, rund 35,9 %. Die absolute Fehlerzahl fällt durch die geringere Menge. Der Fehleranteil steigt leicht. Ein kurzfristiger Vorteil auf eigenen Fragen belegt folglich keine zuverlässige fremde Regel.

Jeder Kopf erfragt 192 direkte Antworten. Im aktiven Zweig stehen 640 Vorhersagen für die Auswahl und bei bestätigter Beziehung weitere 160 für den Parallelzustand an. Pro Verlauf fallen 232 Updates an, davon sind die ersten 32 gemeinsam. Ein aktiver Parallelvergleich benötigt dadurch 432 tatsächliche Updates je Kopf. Die freie Kontrolle hat 768 Auswahlvorhersagen und 232 Updates. Die zusätzliche Rechenarbeit wird separat gezählt.

## E3 · Wer ist bei unbekannten Namen zuständig?

[Zuordnung](../src/vibeweights/role11e.py) · [Geschichten](../scripts/roles11e.py)

Nef und Lum stehen anstelle der Namen A und B im Text. Für jeden Code stellt der Lerner acht Fragen aus 32 Angeboten, bei denen die beiden eingefrorenen Köpfe am stärksten voneinander abweichen. Beide Codes müssen dieselbe Zuordnung unterstützen, jeweils mit mehr als 0,01 Abstand im mittleren quadratischen Fehler. Bleibt die Rolle offen, gelten beide Zuordnungen jeweils für die ganze Geschichte. Nur übereinstimmende Teilantworten werden ausgegeben. Ein entzogener Code reicht aus, um die Zuordnung wieder zu öffnen. Ein widersprüchlicher Beleg führt ebenfalls zur Sperre.

Pro Welt werden beide Permutationen je Start geprüft, also 32 Zuordnungen. Dazu kommen 12.288 Geschichtenfälle mit je zwei Sachfragen, aus 64 Geschichten je Start, sechs Wortbelegungen und zwei Permutationen. Die Belege zur Zuordnung kosten 16 eigene Antworten je Permutation und Verfahren. Die beiden Kopfprognosen über die 64 Kandidaten ergeben 128 Vorhersagen pro Strategie. Die Prüfung ändert keine Gewichte.

| Welt und Verfahren | Richtig | Falsch | Offen | Geschichten gelöst | Teilfragen falsch | Enthaltungen |
|---|---:|---:|---:|---:|---:|---:|
| Nah · Aktiv | 32 | 0 | 0 | 11.792 | 590 | 0 |
| Nah · Zufall | 19 | 0 | 13 | 10.572 | 431 | 1.591 |
| Nah · Rolle offen | 0 | 0 | 32 | 8.800 | 266 | 3.804 |
| Nah · Vertauscht | 0 | 32 | 0 | 9.040 | 3.782 | 0 |
| Fern · Aktiv | 32 | 0 | 0 | 11.830 | 522 | 0 |
| Fern · Zufall | 32 | 0 | 0 | 11.830 | 522 | 0 |
| Fern · Rolle offen | 0 | 0 | 32 | 2.904 | 190 | 10.868 |
| Fern · Vertauscht | 0 | 32 | 0 | 3.044 | 10.872 | 0 |

Die aktive Zuordnung erreicht genau die Ergebnisse der bekannten Rollen. In der nahen Welt schließt sie alle 13 Lücken der Zufallswahl. In der fernen Welt ist bereits die Zufallswahl vollständig richtig. Das Ziel einer zuverlässigen Zuordnung ist erfüllt, der vorab geforderte Vorsprung in beiden Welten bleibt aus. Dass auch mit korrekter Zuordnung 590 bzw. 522 Teilantworten falsch sind, begrenzt den Befund. Ein passender Kopf kann sich in seiner Fachfrage irren. Beide Köpfe können sich sogar auf dieselbe falsche Antwort einigen. Nach Entzug oder Widerspruch entsprechen die Antworten vollständig der offenen Kontrolle.

## E4 · Warum verändert ein Widerruf auch den Partner?

Die erste Antwort von A in der vierten Runde wird ungültig. Ausgehend vom Partnerverlauf werden zuerst die fremden Beispiele durch Wiederholungen ersetzt. Danach entfällt eine eigene Antwort unter exakt denselben Folgefragen. Erst im dritten Schritt dürfen die Köpfe ihre Fragen ohne erlaubten Austausch neu wählen. Die Tabelle zählt pro Kopf geänderte binäre Entscheidungen zwischen benachbarten Varianten. Die letzte Zeile vergleicht Anfang und Ende direkt. Zwischenschritte können sich aufheben.

| Schritt | A nah | B nah | A fern | B fern |
|---|---:|---:|---:|---:|
| Austausch sperren | 68 | 73 | 74 | 77 |
| Eine Antwort entziehen | 0 | 0 | 0 | 0 |
| Fragen neu wählen | 118 | 196 | 118 | 192 |
| Gesamter Widerruf | 114 | 165 | 120 | 139 |

Bei festgehaltenen Folgefragen verändert der Entzug des einzelnen Belegs keine der gemessenen binären Entscheidungen. Das sagt nichts über identische Gewichte aus. Die Neuwahl der Aufgaben allein ändert bei B 196 bzw. 192 Antworten. Für beide Welten und alle 16 Starts sind Bestätigung und vollständige Rücknahme ab Runde drei mit einem Neutraining identisch. Bei Rücknahme erhält A ein Update weniger. Der Hinweis auf den ungültigen Beleg kommt weiterhin von außen.

## E5 und E6 · Konkrete Angebote prüfen

[Auswahl](../src/vibeweights/select11e.py) · [Freigabe](../src/vibeweights/permit11e.py) · E5 mit Starts 821–836, E6 mit Starts 841–856

Ein Kopf kennt nach der gemeinsamen Kalibrierung und 16 eigenen Runden 152 direkte Antworten. Wenn eine Beziehung vorgeschlagen wurde, bietet er dem Partner 64 selbst erfragte Ebenenpunkte mit Antwort an. Jeder Empfänger reserviert 40 Stellen für eigene Gegenproben. Widerspricht auch nur eine Antwort dem Angebot, bleiben **beide** Restlisten gesperrt. Jeder lernt an seinen eigenen 40 bestätigten Antworten. Bei Freigabe kommen 24 fremde Restbeispiele hinzu, sonst 24 Wiederholungen. Die 40 geprüften Antworten sind nie ungeprüft vom Partner übernommene Belege.

Fünf Störwelten ergänzen die beiden kompatiblen Welten und die Welt ohne passende Ebene. Die Lage der beiden Winkelbereiche wird jetzt unabhängig von der Kalibrierung gezogen. Es gibt außerdem den Innenbereich, eine kleine versetzte Insel und je Sender genau eine zufällig verfälschte Nachricht. Die letzten beiden Kontrollen trennen eine räumliche Ausnahme und einen Übermittlungsfehler.

In E5 war der Hauptkandidat die **Überraschungswahl**. Sie fragt zuerst dort nach, wo der angebotene Wert der eigenen Vorhersage am stärksten widerspricht. Sie fand alle 32 verfälschten Einzelnachrichten, gab jedoch je zwei fehlerhafte Restpaare in beiden Winkelwelten und eines in der Inselwelt frei. Die räumliche Suche verfehlte vier Paare mit Einzelfehlern. Deshalb kombiniert E6 auf neuen Starts die 16 überraschendsten Fälle mit 24 weiteren Punkten, die möglichst weit von bereits abgedeckten Positionen liegen.

Eine Fehlfreigabe enthält mindestens eine falsche Antwort unter den 48 verbleibenden Antworten beider Empfänger. Die beiden letzten Spalten bewerten die ungeprüften Reste gesperrter Paare. Ein bereits aufgedeckter Fehler kann eine Sperre begründen, obwohl die übrigen Antworten korrekt sind.

| Prüfung | Vorschläge | Freigaben | Fehlfreigaben | Falsche Belege | Fehlerhafte Reste gesperrt | Saubere Reste gesperrt |
|---|---:|---:|---:|---:|---:|---:|
| E5 · Überraschung | 104 | 52 | 5 | 5 | 24 | 28 |
| E5 · Abstand | 104 | 51 | 4 | 8 | 38 | 15 |
| E5 · Zufall | 104 | 55 | 8 | 13 | 38 | 11 |
| E6 · Kombiniert | 105 | 45 | 0 | 0 | 26 | 34 |
| E6 · Überraschung | 105 | 50 | 5 | 5 | 29 | 26 |
| E6 · Abstand | 105 | 48 | 3 | 6 | 41 | 16 |
| E6 · Zufall | 105 | 59 | 14 | 24 | 37 | 9 |

**E6 erfüllt die Kriterien zur Fehlererkennung.** Von 128 Start-Welt-Paaren haben 23 keinen eindeutigen Vorschlag. Von 105 Vorschlägen lässt die kombinierte Prüfung 45 zu. Das sind alle 32 kompatiblen Paare und 13 Angebote aus Welten mit lokalen Ausnahmen. In diesen 13 konkreten Restpaaren lag keine falsche Antwort vor. Die 26 gesperrten fehlerhaften Paare enthielten 258 falsche Restantworten. 34 weitere Sperren betrafen saubere Restlisten. Die 45 Freigaben liefern 2.160 korrekte Antworten unter den getesteten Bedingungen.

**Warum das keine Garantie ist.** Für jede der 32 kompatiblen Freigaben wählt die unabhängige Prüfung genau einen ungeprüften Punkt von A. Eine andere Empfängerregel kann nur an diesem Punkt abweichen. Die 152 vorherigen eigenen Antworten, alle 40 Prüfantworten und das vollständige Angebot bleiben gleich. Die alternative Welt würde dieselbe Freigabe erhalten und eine falsche Übertragung enthalten. Diese konstruierten Gegenbeispiele sind gesonderte Diagnosen. Sie sind keine beobachteten Fehler im ursprünglichen Lauf.

## Was kostet die Prüfung an Lernerfolg?

| Hauptverfahren | Gemeinsam richtig | Eigene Wiederholung | Freie Wahl | Siege gegen Wiederholung | Siege gegen frei |
|---|---:|---:|---:|---:|---:|
| E5 · Nah | 7.691 | 7.594 | 7.749 | 9 | 8 |
| E5 · Fern | 7.678 | 7.612 | 7.769 | 11 | 3 |
| E6 · Nah | 7.686 | 7.658 | 7.797 | 10 | 4 |
| E6 · Fern | 7.683 | 7.670 | 7.827 | 8 | 3 |

Hauptverfahren sind die Überraschungswahl in E5 und die Kombination mit zeitlicher Lernreihenfolge in E6. Für einen Vorteil waren je Welt mindestens neun Siege aus 16 Starts und ein positiver Saldo gegen beide Kontrollen gefordert. In E6 gewinnt die Kombination gegen eigene Wiederholung 28 bzw. 13 gemeinsame Treffer. Gegen freie Wahl verliert sie 111 bzw. 144. Auf denselben 40 Prüfantworten in der Reihenfolge der Prüfpriorität ergeben sich 7.669 bzw. 7.655 Treffer, 17 bzw. 28 weniger als in zeitlicher Reihenfolge. Die Freigaben bleiben identisch.

E5 und E6 verwenden je Kopf 192 direkte Antworten und 216 Updates. Bei einem Vorschlag fallen 512 Auswahlvorhersagen an. Die Überraschungswahl erfordert weitere 64 Vorhersagen, die räumliche Suche 2.228 Distanzberechnungen und die Kombination 64 Vorhersagen sowie 1.980 Distanzberechnungen. Ohne Vorschlag sind es 672 Auswahlvorhersagen. Die durchgehend freie Kontrolle nutzt 768. Der Versuch vergleicht ein festes Lehrbudget. Er misst keine Gleichheit der Laufzeiten oder der Arbeitsspeichernutzung.

## Schutz des Weltbildkerns und Prüfpfad

[Speicherstände](../src/vibeweights/guard11e.py) binden beide Rollen an die vollständige Basis, die Revision, die Unterrichtshistorie und den extern erwarteten Kontext. Je Start werden 256 Aufgaben in jedem der vier alten Fächer vor und nach den Unterrichtsvarianten geprüft. Über die drei Gruppen bleiben alle 49.152 Altentscheidungen identisch. Der vollständige Basiszustand bleibt ebenfalls unverändert. Die alten Fächer lesen konstruktiv nur die geschützte Basis. Bei späterem autorisiertem Unterricht am Kern selbst gilt weiterhin die Einschränkung aus [PT11D](PT11D_RESULTS.md).

Alle 960 Negativkontrollen der ersten Reihe wurden abgewiesen. Später gilt der Prüfbeleg nur für genau beide Angebotslisten, ihre Reihenfolge, die gewählten Prüfstellen, die eigenen Antworten und den erwarteten Kurs. Entzug einer Prüfantwort macht den alten Beleg unbrauchbar. Eine neue Prüfung mit der Lücke lässt keinen Austausch zu. Der Host muss die aktuellen Vergleichsbelege unabhängig aufbewahren. Wer die erwarteten und die gelieferten Daten zugleich ersetzen kann, bleibt außerhalb des Versuchs.

Die [automatischen Prüfungen](../.github/workflows/pt11e.yml) erzeugen die Messdaten bytegenau neu. Die [erste Nachrechnung](../tests/replay11e.py) bestätigt 96 Verläufe, alle 3.840 gerundeten Fehlerdifferenzen und 294.912 Einzelentscheidungen. Die [zweite Nachrechnung](../tests/replay_offers11e.py) prüft in E5 und E6 die Auswahl aus den angebotenen Beispielen, die Prüfreihenfolge, die Zustände und 958.464 bzw. 1.612.800 Einzelentscheidungen in Fällen mit Vorschlag. Die größte absolute Gewichtsabweichung über diese Nachrechnungen liegt unter 7 × 10⁻¹⁵. Die Nachrechnung beginnt bei den protokollierten PT11A-Basen. Die [Tabellenprüfung](../tests/check_tables11e.py) liest die Zeilen der drei Ergebnisdateien erneut ein.

Mit Python 3.12 und Bash aus dem Repository ausführbar. Das temporäre Verzeichnis enthält die vollständigen lokalen Verlaufsdaten.

```bash
set -e
export PYTHONPATH=src
work=$(mktemp -d)
python -m unittest discover -s tests -p 'test_*11*.py'
for trial in permission11e offers11e mixed11e
do
  python "scripts/trial_$trial.py" --journal-dir "$work/$trial" > "$work/$trial.json"
  cmp "$work/$trial.json" "docs/evidence/pt11/$trial.json"
done
python tests/replay11e.py --journal-dir "$work/permission11e"
python tests/replay_offers11e.py --journal-dir "$work/offers11e"
python tests/replay_offers11e.py --mixed --journal-dir "$work/mixed11e"
python tests/check_tables11e.py
```

## PT11F · Kann der Partner eine gute Frage beisteuern?

Den Partner zunächst nur einen interessanten Eingang vorschlagen lassen. Der Empfänger entscheidet, ob er dort selbst nachfragt, und lernt nur mit einer eigenen bestätigten Antwort. Bei gleicher Zahl eigener Lehrantworten gegen freie Unsicherheitswahl, zufällige Partnervorschläge und eine Variante ohne Partner testen. Die Zahl der Anfragen, der Gewinn pro Anfrage, die neue Aufgabenwahl nach Widerruf und die Altantworten getrennt ausweisen. Die Identität der zwei Rollen weiterhin aus Belegen prüfen. Kein Wechsel in Klasse 1.
