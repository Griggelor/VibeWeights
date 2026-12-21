# PT11C · Wie viel darf eine neue Lektion am gemeinsamen Kern ändern?

21. Dezember 2026 · [PT11A/B](PT11_RESULTS.md) · [Roadmap](ACTIVE_ROADMAP.md) · [Plan C1–3](PT11C_PLAN.md) · [Plan C4](PT11C_EXTENSION.md) · [Plan C5](PT11C_PROJECTED.md)

**Entscheidung für den nächsten Versuch.** Wir nehmen die während des Trainings auf vier lokale Zusatzgewichte begrenzte Variante und die Auswahl unsicherer Beispiele als Kandidaten mit. Nach 96 weiteren Unterrichtsblöcken löst sie 7.951 von 8.192 neuen Schalteraufgaben. Eine komplette private Kernkopie schafft 7.966. Das selbstständige Erfinden von Beispielen bringt in dieser Runde keinen Vorteil. Bei unklaren Geschichten hilft es, die möglichen Folgen getrennt zu prüfen.

Drei Versuchsreihen verwenden 48 neue Starts. Alle beginnen nach derselben PT11A-Vorgeschichte. Jeder Vergleich gilt innerhalb seiner eigenen 16 Starts. Die Ergebnisse von C1–3 führten zum [vorab festgelegten Zusatzversuch C4](https://github.com/Griggelor/VibeWeights/commit/d8bbd219c173031c8808c014f20400b6a646042b). Dessen Fehlschlag führte zum [vorab festgelegten C5](https://github.com/Griggelor/VibeWeights/commit/16543963d321e9219b0f70426cc21388c08f723b). Die späteren Erfolge ändern die früheren Entscheidungen nicht.

## Was „Kern“ hier bedeutet

Vier alte Köpfe und ein Schalterkopf greifen auf dieselben 16 Parameter zu. Ein lokal unveränderter Kopf kann durch neue gemeinsame Gewichte seine früheren Antworten verlieren. Wir messen die Folgen an vier bekannten synthetischen Entscheidungsregeln. Das ist eine Vorstufe zum Schutz des Weltbilds. Das Experiment identifiziert weder von selbst eine tragende Überzeugung noch die Abhängigkeiten eines großen Sprachmodells. Die Aufgabe liefert dem System die Fachkennung. Ein Programm übernimmt Grammatik, Identität und Mengenrechnung.

Der Unterricht umfasst 24 Runden. Das kleine Netz bewertet in jeder Runde 32 unbeschriftete Angebote und bekommt nur für acht ausgewählte Fragen Rückmeldung. 768 Vorhersagen für die Wahl und 192 Lernschritte je aktivem Arm. Die Rückmeldung stammt aus einer kontrollierten linearen Lehrregel. Damit lässt sich selbstständige Auswahl messen. Die Wahrheit der Antworten kommt weiterhin von außen.

## C1 · Was langsames Lernen bewirkt

[Unterricht und Wiederherstellung](../scripts/core11c.py) · [Messlauf](../scripts/trial_pt11c.py) · [Prüfkriterien](../src/vibeweights/pt11c.py) · [Daten C1–3](evidence/pt11/pt11c.json)

Starts 401–416. Je Start 512 Schalteraufgaben und viermal 256 Altaufgaben. Die alten Fächer entsprechen den Köpfen old_a, old_b, new und omitted. Das in PT10 neue Fach gehört inzwischen zum Altbestand. Die nachstehende Tabelle verwendet dieselbe Strategie für die Wahl der acht unsichersten Angebote. Der Schalterkopf lernt mit Basisrate 0,08. Nur der Faktor des gemeinsamen Kerns variiert.

| Kernfaktor | Schalter von 8.192 | Anteil | Alte Treffer verloren | Alte Treffer gewonnen | Netto alt |
|---|---:|---:|---:|---:|---:|
| Vor Unterricht | 7.775 | 94,91 % | 0 | 0 | 0 |
| 1 | 7.976 | 97,36 % | 728 | 149 | −579 |
| 0,1 | 7.906 | 96,51 % | 114 | 49 | −65 |
| 0,01 | 7.848 | 95,80 % | 12 | 5 | −7 |
| 0 | 7.846 | 95,78 % | 0 | 0 | 0 |

**Die langsamere Variante verfehlt eine von vier Bedingungen.** Von 0,1 auf 0,01 sinkt die Zahl verlorener alter Treffer um 89,5 %. Der größte Nettoverlust in einem Fach beträgt vier von 4.096. Gegenüber dem Eingang gewinnt der Schalter 73 Treffer und elf Starts. Aber 58 Treffer Rückstand gegenüber 0,1 entsprechen 0,71 Prozentpunkten. Zulässig waren höchstens 0,5. Im Mittel beträgt die euklidische Änderung des Kerns bei den vier Faktoren 1,37148, 0,24263, 0,02637 und null. Geringe Bewegung schützt das alte Verhalten und beschränkt hier die Anpassung.

**Welcher Teil trägt den Gewinn?** Ausgehend von 7.906 Treffern bei 0,1 bleiben nach Zurücksetzen nur des Kerns 7.836 und nach Zurücksetzen nur des Schalterkopfs 7.871. Der ursprüngliche Kern stellt gleichzeitig alle vier alten Fächer wieder her. Eine Privatkopie für den Schalter erhält alle 7.906 Treffer und alle 15.870 vorher richtigen Altantworten. Das gelingt durch getrennten Zugriff und kostet 16 zusätzliche Kerngewichte. Dieser Befund begründet C4.

**Nach 96 weiteren Achterblöcken** üben die ersten zwei alten Köpfe abwechselnd, ohne Schalterwiederholung. In der ersten Auswertung haben wir irrtümlich auch für diese beiden geübten Köpfe bei eingefrorenem Kern identische Antworten verlangt. Der Abbruch zeigte im ersten Start beim ersten alten Kopf einen Verlust und einen Gewinn. Der betreffende Kopf hatte absichtlich Updates erhalten. Die korrigierte Prüfung verlangt hier Identität für die zwei ausgesparten Köpfe und vor dem Folgeunterricht für alle vier. Ein Regressionstest deckt beides ab. Die Leistungsgrenzen blieben gleich.

| Variante | Schalter direkt | Gleiche Aufgaben später | Frische Aufgaben später | Alt gesamt auf frischen Aufgaben von 16.384 |
|---|---:|---:|---:|---:|
| 0,1 | 7.906 | 7.896 | 7.899 | 15.901 |
| 0,01 | 7.848 | 7.848 | 7.876 | 15.961 |
| 0 | 7.846 | 7.846 | 7.872 | 15.960 |
| Eigener Kern für den Schalter | 7.906 | 7.906 | 7.905 | 15.957 |

Der neue Altbestand startet bei 15.942 richtigen Antworten. Die private Kopie schützt den Schalter vor dem weiteren Unterricht. Die übrigen Fächer teilen weiterhin einen lernenden Kern. Die Zeitabstände sind weitere Updates, keine verstrichenen Monate.

## C2 · Wer bestimmt die nächste Frage?

[Auswahl](../scripts/inquiry11c.py) · [Eigene Aufgaben](../scripts/imagine11c.py) · [Bericht mit gepaarten Starts](evidence/pt11/pt11c.json)

| Auswahl bei Faktor 0,1 | Schalter nach 8 Runden | Nach 24 Runden | Gegen Zufall | Gewonnene Starts gegen Zufall |
|---|---:|---:|---:|---:|
| Zufall | 7.855 | 7.854 | 0 | – |
| Unsicherheit | 7.877 | 7.906 | +52 | 11 |
| Unsicherheit und Richtungsvielfalt | 7.863 | 7.902 | +48 | 10 |
| Selbst erzeugte Grenzfälle | 7.750 | 7.785 | −69 | 2 |

Die Unsicherheitswahl besteht die vorab gesetzten Kriterien. Das ausgesparte Fach fällt um 43 von 4.096. Die zusätzliche Vielfalt bringt gegenüber einfacher Unsicherheit vier Treffer weniger und fünf gewonnene Starts. Sie benötigt je Start zusätzlich 2.016 Richtungsvergleiche sowie 384 Normierungen und nutzt Vorwissen über die Symmetrie der Aufgabe. Beim Zufallsarm dienen die 32 Bewertungen der Kostenangleichung. Die tatsächliche Laufzeit wurde nicht angeglichen.

Die generierende Variante verbindet sichere, gegensätzliche Einschätzungen durch Interpolation der geschätzten Werte vor der Sigmoidfunktion. Sie erzeugt 3.071 eigene von 3.072 Fragen, eine stammt aus dem ursprünglichen Angebot. Die Entscheidung, wo die Grenze vermutet wird, kann selbst fehlerhaft sein. Die lineare Interpolation garantiert bei einem nichtlinearen Netz kein Signal mit exakt 50 % vorhergesagter Wahrscheinlichkeit. Die Ergebnisse zeigen einen Nachteil der untersuchten Wahl. Sie trennen mögliche Ursachen wie Lage, Reihenfolge und mangelnde Streuung noch nicht.

**Eine falsche Lehrantwort verändert auch die nächsten Fragen.** Wir kehren die erste ausgewählte Antwort in Runde neun um. Bei Korrektur ändern sich in 13 von 16 Starts insgesamt 33 spätere Auswahlrunden. Alle 16 korrigierten und alle 16 widerrufenen Verläufe stimmen einschließlich Fragen, Labels und Gewichten exakt mit dem jeweiligen vollständigen Neutraining überein. Nach dem Wiederöffnen des achten Stands sind 16 statt 24 Runden zu rechnen. Das entspricht 512 Auswahlvorhersagen und 128 Updates bei Korrektur, 127 bei Entzug. Neue Fragen erfordern erneut die Lehrfunktion. Das Experiment nimmt an, dass die fehlerhafte Auskunft bereits identifiziert wurde.

## C3 · Bei Unsicherheit nur die betroffene Antwort offenlassen

[Leser und Schlussfolgerung](../src/vibeweights/ambiguity11c.py) · [Unabhängige Bilanzrechnung](../scripts/stories11c.py) · [Messwerte](evidence/pt11/pt11c.json)

Pro Start 64 Geschichten mit drei bedingten und vier festen Handlungen. Die Schilder wechseln und die Frage betrifft abwechselnd die verdeckte oder eine andere Dose. Dieselben 1.024 Geschichten durchlaufen je sechs Wortwelten. Daraus entstehen 6.144 Fälle mit je einer Mengen- und einer Vergleichsfrage. Diese 12.288 Antworten sind abhängig. Für jedes unsichere Signal mit 0,30 < p < 0,70 bleiben beide Möglichkeiten erhalten. Nur wenn alle verbleibenden Entwicklungen dieselbe Teilantwort ergeben, darf sie ausgegeben werden.

| Referenz mit Faktor 0,1 | Richtig | Falsch | Enthaltung | Anteil beantwortet | Fehler unter Antworten |
|---|---:|---:|---:|---:|---:|
| Immer entscheiden | 11.817 | 471 | 0 | 100 % | 3,83 % |
| Unsichere Folgen getrennt prüfen | 10.771 | 23 | 1.494 | 87,84 % | 0,21 % |
| Zusätzlich zweiten Wortbeleg entziehen | 4.933 | 5 | 7.350 | 40,19 % | 0,10 % |
| Exakte Schalter | 12.288 | 0 | 0 | 100 % | 0 % |
| Exakte Schalter nach Entzug | 5.610 | 0 | 6.678 | 45,65 % | 0 % |

Die Regel vermeidet 448 Fehler und hält zugleich 1.046 vorher richtige Antworten zurück. Beide Kriterien bestehen. Das Band ist eine feste Vorgabe. Selbstbewusste Fehler außerhalb des Bandes bleiben möglich. Der separate Prüfer rechnet alle acht Schalterkombinationen anhand physischer Objektpositionen nach. Nach Entzug berücksichtigt er zusätzlich beide noch möglichen Wortbelegungen. Die Wortbedeutung gilt durchgehend für dieselbe Geschichte.

Bei harter Wahl stimmen in 5.750 Geschichten beide Endantworten, aber nur in 5.496 auch alle drei Schalterentscheidungen. Die 254 übrigen Erfolge verdecken mindestens einen Schalterfehler. In den Rohdaten prüft „strict“ auch bei selektiven Antworten die darunterliegende harte Entscheidung. Die vier getesteten Modelle sind die Unsicherheitsarme mit 0,1, 0,01 und 0 sowie der Eigenentwurf. Sie liefern bei selektiver Wahl 23, 34, 36 beziehungsweise 123 falsche Teilantworten. C5 ist ein separater Schalterversuch. Die Geschichtswerte sind für diesen neuen Kandidaten noch nicht nachgewiesen.

## C4 · Was bleibt von einem privat gelernten Kern?

[Kompression](../src/vibeweights/local11c.py) · [Versuch](../scripts/trial_local11c.py) · [Rohdaten](evidence/pt11/local11c.json)

Neue Starts 501–516. Der Schalter erhält eine temporäre Kopie mit voller Lernrate. Um weniger Werte zu behalten, nutzen wir die bereits gespeicherte Richtung des Schalterkopfs. Sei u dessen normierter Vektor ohne Bias und D die gelernte Änderung der 4×4-Matrix. Wir speichern nur vier Zahlen v = Dᵀu. Beim Schalteraufruf wird zum aktuellen Kern die Matrix uvᵀ addiert. Die anderen Köpfe greifen auf den gemeinsamen Kern zu. Bei festem u minimiert diese Projektion den quadratischen Darstellungsfehler der Matrix. Sie minimiert nicht zwingend die Zahl falscher Antworten.

| Variante | Direkt von 8.192 | Nach Folgeunterricht, neuer Bestand |
|---|---:|---:|
| Vorher | 7.831 | 7.828 |
| Nur den geänderten Kopf übertragen | 7.623 | 7.597 |
| Nachträglich vier Werte übertragen | 7.895 | 7.861 |
| Volle private Matrix mit Faktor 1 | 7.946 | 7.928 |
| Volle private Matrix mit Faktor 0,1 | 7.922 | 7.899 |

Die vier Werte helfen gegenüber dem allein übertragenen Kopf an beiden Messpunkten in 13 Starts. Sie liegen jedoch um 51 und 67 Treffer hinter der vollen Kopie. Die Grenze erlaubt höchstens 40. Ein zweiter Test mischt vier unsichere Originalpunkte mit vier generierten Fragen, in allen Runden vollständig. Er erreicht direkt 7.908 gegenüber 7.823 bei reinem Entwurf und 7.946 bei reiner Unsicherheitswahl. Der Mix gewinnt gegen Letztere nur sieben Starts. Die Nachprüfung hat die Bindung der Berichte an Startnummern und Synthesezahlen ergänzt. Sämtliche ursprünglichen Messwerte blieben identisch.

## C5 · Während des Lernens mit vier Zusatzgewichten auskommen

[Versuch](../scripts/trial_projected11c.py) · [Rohdaten](evidence/pt11/projected11c.json) · [Unabhängige Rekursion](../tests/test_projection_audit11c.py)

Neue Starts 601–616. Nach jedem Update projizieren wir die Änderung auf die aktuelle Richtung des Schalterkopfs. Mit dieser reduzierten Darstellung wird bereits die nächste Übung gelöst. Der Kandidat hat also Gelegenheit, mit der tatsächlich verfügbaren Darstellung weiterzulernen. Beim Fachwechsel bleiben die vier Werte unverändert. Später wird der inzwischen veränderte gemeinsame Kern verwendet. Das Modell erhält den früheren Kern nicht zurück.

| Schalter | Direkt nach 24 Runden | Neue Eingaben nach 96 alten Blöcken |
|---|---:|---:|
| Eingangsstand auf dem jeweiligen Bestand | 7.711 | 7.730 |
| Vollständige private Kernkopie | 7.966 | 7.966 |
| Projektion erst am Ende | 7.895 | 7.934 |
| Schrittweise Projektion, Zufallswahl | 7.891 | 7.909 |
| Schrittweise Projektion, Unsicherheitswahl | **7.945** | **7.951** |

**Der vorab bestimmte Kandidat besteht beide Vergleiche.** Gegen die volle Kopie fehlen direkt 21 und später 15 Treffer, also 0,26 und 0,18 Prozentpunkte. Gegen die nachträgliche Projektion gewinnt er 50 und 17 Treffer bei elf und zwölf Startsiegen. Gegen die Zufallsauswahl gewinnt er 54 und 42 Treffer bei zwölf und zehn Startsiegen. Der frische Bestand ist ein anderer Test. Der Unterschied zwischen 7.945 und 7.951 belegt keinen Lernzuwachs über die Pause.

Während der neuen Schalterlektion bleiben alle 16.384 alten Entscheidungen gleich, darunter 15.926 richtige. Das ist eine konstruktive Folge der vorgegebenen Trennung. Während des späteren Fachunterrichts ändern sich alte Antworten. Auf dem frischen Bestand gehen gegenüber dem Eingang 63 frühere Treffer verloren und 65 kommen hinzu. Der Stand mit und ohne lokalen Zusatz liefert weiterhin exakt die gleichen alten Antworten.

Vier statt 16 zusätzliche Parameter bedeuten 75 % weniger dauerhaft gespeicherte Werte für diese lokale Kernänderung. Der Kopf mit fünf Werten ist in beiden Varianten vorhanden. Die komplette Arbeitsmatrix wird im Versuch vorübergehend benötigt. Pro Start fallen 192 Projektionen und Rekonstruktionen an. Bei der Auswertung wird der lokale Zustand wieder aufgebaut. Eine Beschleunigung oder entsprechende Senkung des gesamten Speicherbedarfs ist damit nicht belegt.

## Prüfung und Fortsetzung

Im [GitHub-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/50800420055) bestanden alle 50 Vorschultests. Die drei Berichte wurden bytegleich reproduziert.

Der unabhängige Skalarprüfer hat für C1–3 alle 192 regulären Trainingsverläufe mit 4.608 Auswahlen und 384 gespeicherten Zuständen nachgerechnet. 196.608 harte Schalterentscheidungen und alle 1.920 Ergebnisgruppen stimmen. Die größte Abweichung eines Parameters beträgt 1,78 × 10⁻¹⁵. In C5 bestätigt eine direkte Rekursion für die vier Werte ohne Bildung der lokalen 4×4-Matrix sämtliche Treffer, Verluste und Gewinne sowie 48 Auswahlbelege. Größte Parameterabweichung 5,67 × 10⁻¹⁵. Diese Prüfungen teilen Ausgangszustände und Aufgabendefinitionen mit dem Experiment. Beispiele der beiden unabhängigen Rechnungen stehen in den [Skalartests](../tests/test_audit11c.py) und [Projektionstests](../tests/test_projection_audit11c.py).

**PT11D bleibt Vorschule.** Die vier lokalen Werte jetzt in der dreifach bedingten Geschichte prüfen, auch nach Korrektur, Widerruf und Änderung des gemeinsamen Kerns. Zwei gleichzeitig lernende lokale Fähigkeiten und einen falschen Zugriff auf den fremden Kopf einbeziehen. Vergleich mit gleich viel Speicher, vollständiger Privatkopie und unverändertem Modell. Solange die Fachkennung vorgegeben ist, bleibt selbstständige Zuständigkeit offen. Keine Aktivierung im Produkt und kein Wechsel in Klasse 1.

### Reproduktion

Python 3.12 mit Standardbibliothek im Projektstamm. Der [Workflow](../.github/workflows/pt11c.yml) vergleicht jeden vollständigen Bericht mit den versionierten Zahlen.

```bash
export PYTHONPATH=src
python -m unittest discover -s tests -p 'test_*11*.py'
out=$(mktemp -d)
for name in pt11c local11c projected11c
do
  python "scripts/trial_$name.py" > "$out/$name.json" || exit 1
  cmp "$out/$name.json" "docs/evidence/pt11/$name.json" || exit 1
done
```

Optional speichern `trial_pt11c.py` und `trial_projected11c.py` mit `--journal-dir` in je einem leeren Ordner die Versuchszustände beziehungsweise die lokalen C5-Zusätze und die Vorläuferjournale. In C1–3 enthält „scores“ je Variante und Start die Reihenfolge Schalter, old_a, old_b, new und omitted. Je Tripel stehen Treffer, Verlorene und Hinzugewonnene relativ zum jeweiligen Eingang. „@96later“ nutzt denselben Bestand. „@fresh“ vergleicht mit dem Eingang auf frischem Material. „story_by_seed“ nennt harte Fehler, selektive Fehler und Enthaltungen. In C4 und C5 steht die gleiche Tripelreihenfolge unter „rows“ je Start. „before“ beziehungsweise „same_before“ und „fresh_before“ sind absolute Eingangstreffer.

Für den [vollständigen Skalarabgleich](../tests/replay11c.py) die Modellstände in zwei getrennten Verzeichnissen behalten.

```bash
export PYTHONPATH=src
out=$(mktemp -d)
python scripts/trial_pt11c.py --journal-dir "$out/first" > "$out/pt11c.json"
python scripts/trial_projected11c.py --journal-dir "$out/last" > "$out/projected11c.json"
python tests/replay11c.py --original "$out/first" --projected "$out/last"
```
