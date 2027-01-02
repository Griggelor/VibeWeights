# PT12N43–N51 · Welcher Wirt hilft dem Schüler?

2. Januar 2027 · [Basis](https://github.com/Griggelor/VibeWeights/commit/3c4eff6b95d4bcf6a3848e44d266c4d894ec4b40) · [Vorprüfung](PT12N43_COVERAGE.md) · [Plan](PT12N43_PLAN.md) · [Messdaten und Nachbau](evidence/pt12/choice/) · [Bedienung](evidence/pt12/choice/Anleitung.txt)

**Entscheidung.** Der Symbiont kann einen Wirt gezielt befragen, einen anderen zurückstellen, einen eigenen Kopf behalten und auf Widerspruch mit einer eigenen oder fremd beeinflussten Revision reagieren. Seine Entscheidungen sind noch nicht zuverlässig genug für einen automatischen Wechsel der aktiven Population. Die selbst zugeteilte Variante löste bei den Türen 241 von 256 Aufgaben, bei den Vögeln 191. Die bisherige fortlaufende Methode erreichte 242 und 193. Der neue Schüler benötigte dafür in der Wiedergabe jeweils 640 statt 768 Wirtswerte. Das vorab geforderte Ziel gleicher oder besserer Qualität bei geringeren Kosten wurde verfehlt. Weltbildkern, aktive Population und Cale bleiben unverändert.

## N43 · Vier echte Wirte und unabhängige Fragen

Die archivierten Schalter und Bäume dienten der Entwicklung. Die Vorprüfung ergab 106 Gleichstände unter den vier Stimmen bei 288 Fragen. Dieselben Versionen von Qwen3-0.6B, Phi-1.5, Granite-4.0-350M und Gemma-4-E2B-IT Q4_0 wurden für [Türen](https://github.com/Griggelor/VibeWeights/actions/runs/53302245764) und [Vögel](https://github.com/Griggelor/VibeWeights/actions/runs/53302892117) auf GitHub erneut ausgeführt. Gewichtsdigests gegen PT12N, Fragen und Aufzeichnungsprüfsummen wurden geprüft. Je Serie acht neue englische Regeln, jede mit 24 Eingaben pro Wirt. Zusammen 1.536 neue tatsächlich gemessene Logitdifferenzen für B gegenüber A. Die zusätzlichen projizierten Aktivierungen der drei Transformers-Modelle sind archiviert, in dieser Runde verwendet der Schüler nur die Logitdifferenzen. Keine weiteren Modellaufrufe für die Vergleichsvarianten.

Die beiden Serien verwenden unterschiedliche Wortfelder und Aufteilungen der 64 möglichen Sechs-Bit-Muster. Komplementäre Paare bleiben zusammen. Der Schüler erhält eine separate Aufgabe, sechs Bits und anonymisierte Quellen. Er bekommt weder die englischen Regeln noch Modellnamen oder Prüfantworten des Abschlusstests. Je Aufgabe sind 24 Wirtsfragen und acht weitere Eingaben für eigene Urteile verfügbar. Richtige Binärurteile liefert ein externer Prüfer auf Anfrage. Der Abschlusstest enthält die übrigen 32 Muster. Ein frischer Python-Prozess erhält nur anonyme Köpfe, Inferenzcode und Eingaben. Die Antworten werden außerhalb des Prozesses gewertet. Eine zugewiesene Aufgabe mit neuen Eingaben ist keine unbekannte Aufgabenart für ein frei sprechendes Modell.

Ein Agent erstellte die Aufgaben mit unabhängigem Prüfer, ein zweiter die [Vergleichsmethode](evidence/pt12/choice/opponent.py), ein dritter prüfte den [Modellkern](../tests/test_choice12.py). Die Modellaufnahmen liefen parallel zur Entwicklung. Die Festlegungen erfolgten vor Einsicht in die neuen Messungen. Die Verblindung betrifft die Auswahl der Verfahren, die Aufgabenersteller kannten die Regeln. Ein zu breiter Testaufruf des zweiten Agenten führte nach Erstellung seiner Variante zusätzlich die fünf Strukturtests der ersten Serie aus. Er nutzte keine Wirtsdaten. [Erste Festlegung](https://github.com/Griggelor/VibeWeights/commit/6f36b4662ebb28709f1b75dc1257fb72b8e7e3b1) · [zweite Festlegung](evidence/pt12/choice/NEXT.md) · [Stand vor der zweiten Auswertung](https://github.com/Griggelor/VibeWeights/commit/d0bffcdb8453d9d674db28ce2b7ae4586a43506f).

## N44–N46 · Eigenes Wissen, Vorschläge und Wechsel

Der [Schüler](../src/vibeweights/choice12.py) beginnt mit vier eigenen Fragen. Die bisherigen einfachen und paarweisen Merkmale sowie kompilierte Verzweigungen liefern 2.112 unterschiedliche Gewichtsvektoren. Je Komplexitätsgruppe ist die Anfangsmasse gleich. Die Korrelation zentrierter Wirtswerte mit den Vorhersagen priorisiert Kandidaten. Das Quadrat lässt auch systematisch umgekehrte Richtungen zu. Die Richtung klärt der unabhängige Prüfer. Der Schüler wählt möglichst trennscharfe Fragen, bei Uneinigkeit bevorzugt zwischen bisherigem Kopf und Herausforderer. Danach bleibt der alte Kopf, solange kein bestätigtes Gegenbeispiel vorliegt. Eine Änderung muss sämtliche weiterhin gespeicherten Urteile erfüllen. Kein früheres Beispiel darf stillschweigend überstimmt werden.

Eine **Übernahme** zählt bei einem geänderten Gewichtsvektor, wenn der Vorschlag mit Wirtseinfluss von dem rein lokalen Kandidaten bei denselben erhaltenen Antworten abweicht. Eine **eigene Revision** kann dennoch durch eine vom Wirt angeregte Frage ausgelöst worden sein. Die Zuordnung beschreibt die letzte direkte Auswahl. Sie sagt weder, dass der gesamte Kopf im Wirt identisch existiert, noch dass alle Merkmale von dieser Quelle stammen. Der Verlauf der Fragen kann bei einem vollständigen Entzug der Quelle anders ausfallen.

Der private Lernstand bindet Kandidatenraum und Eingabereihenfolge, eigene Antworten, verbrauchte Fragen und Quellenkennung. Das Inferenzmodell braucht nur Gewichte und Bias. Bei der Gegenprüfung ließ ein fehlendes späteres Urteil bestätigte Teilantworten verschwinden. Diese bleiben jetzt separat vorgemerkt und sind bei Fortsetzung verbindlich. Außerdem konnten Vergleichsverfahren die Herkunft eines unveränderten Kopfes umschreiben. Die Zuordnung wechselt jetzt nur mit dem Kopf. Ein synthetischer Test startet mit sechs bereits richtigen Köpfen und drei ungeeigneten Signalen je Kopf. Alle Antworten auf den 64 Mustern bleiben nach erneutem Laden erhalten. Ein falsches, aber mit einer anderen Regel verträgliches Urteil wird dagegen weiter als verbindlich behandelt.

Die Entwicklungsdaten zeigten 256/256 und 120/128 Treffer für die gewählte feste Folge, gegenüber 220 und 109 im gleichartigen Eigenunterricht. Frühere Einzelquellen erreichten maximal 241 und 124. Nach nur acht Messwerten je Quelle automatisch über weitere 16 zu entscheiden brachte 231 und 120. Den Suchraum bei Neustart erneut zu binden war unnötig teuer. Das Zwischenspeichern der unveränderlichen Bindung reduzierte einen lokalen Vergleichslauf von 16,75 auf 3,92 Sekunden bei gleichen Ergebnisdateien. Einzellauf, keine allgemeine Leistungszusage.

## N47 · Replikation und Gegenproben

[Türen](evidence/pt12/choice/fresh-result.json) · [Vögel](evidence/pt12/choice/confirm-result.json) · [Zusatzprüfung Türen](evidence/pt12/choice/fresh-follow.json) · [Zusatzprüfung Vögel](evidence/pt12/choice/confirm-follow.json). T und V bezeichnen die beiden Serien. Urteile zählen Anfragen an den Prüfer, bei fehlendem sechstem Urteil bleiben 56 verwertbare Antworten. Die Sparzahlen beschreiben die abgerufenen Aufzeichnungen bei der Wiedergabe. Die Erhebung selbst hat bei allen vier Wirten alle Werte berechnet. Die Einzelvergleiche messen jeweils einen Schüler mit nur einer Quelle und eigenem Unterricht. Sie sind keine direkten Modellbenchmarks.

| Verfahren | Türen richtig / 256 | Vögel richtig / 256 | Wirtswerte T / V | Urteile T / V |
|---|---:|---:|---:|---:|
| Eigenstand nach vier Urteilen | 151 | 131 | 0 / 0 | 32 / 32 |
| Eigenunterricht gleicher Suchraum | 197 | 189 | 0 / 0 | 64 / 64 |
| Bisheriger Eigenunterricht | 216 | 192 | 0 / 0 | 63 / 64 |
| Nur Qwen3 | 208 | 200 | 192 / 192 | 64 / 64 |
| Nur Phi | 225 | 189 | 192 / 192 | 63 / 64 |
| Nur Granite | 230 | 192 | 192 / 192 | 64 / 64 |
| Nur Gemma | 236 | 196 | 192 / 192 | 63 / 63 |
| Bisher gemeinsam | 238 | 178 | 768 / 768 | 64 / 64 |
| Bisher fortlaufend | 242 | 193 | 768 / 768 | 64 / 63 |
| Bisher mit Verzweigungen | 215 | 181 | 0 / 0 | 64 / 64 |
| Unabhängige Auswahl | 182 | 169 | 768 / 768 | 64 / 64 |
| Letztes Signal ungeprüft | 158 | 174 | 768 / 768 | 0 / 0 |
| Feste Folge mit Veto | 223 | 193 | 768 / 768 | 64 / 64 |
| Feste Folge ohne Veto | 223 | 192 | 768 / 768 | 64 / 64 |
| Feste Folge verschoben | 225 | 178 | 768 / 768 | 63 / 64 |
| Sechstes Urteil fehlt | 210 | 180 | 768 / 768 | 64 / 64 |
| Sechstes Urteil falsch | 166 | 167 | 768 / 768 | 64 / 64 |
| Feste Verteilung 24/24/24/8 | 230 | 197 | 640 / 640 | 64 / 64 |
| Selbst verteilt, Signale verschoben | 183 | 184 | 640 / 640 | 64 / 64 |
| Selbst verteilt | 241 | 191 | 640 / 640 | 64 / 64 |
| Danach einfach weiterlernen | 229 | 198 | 640 / 640 | 83 / 89 |
| Nachprüfung ohne Mutation | 230 | 206 | 640 / 640 | 88 / 91 |
| Nachprüfung mit Mutation | 248 | 199 | 640 / 640 | 92 / 94 |
| Eigenunterricht mit Nachprüfung | 229 | 209 | 0 / 0 | 86 / 94 |

Der zuerst festgelegte Weg **all** traf auf den neuen Türdaten 223-mal. Er übertraf den eigenen gleichartigen Unterricht, blieb aber hinter dem bisherigen gemeinsamen Verfahren und der besten Einzelquelle. Die verschobene Zuordnung ergab sogar 225. Unter allen 24 Reihenfolgen lagen die Ergebnisse bei 208–241, bei den Vögeln bei 173–200. Diese Wiederholungen verwenden dieselben Fälle. Es gibt keine allgemeine Rangfolge der Wirte.

Auf Basis der Türdaten wurde vor der Vogelauswertung **shop3** als Hauptweg für die zweite Serie festgelegt. Diese Variante nimmt je acht Werte von vier anonymen Quellen und ordnet sie nach der Differenz zwischen höchster und mittlerer Unterstützung der verbliebenen Regeln. Sie kann bei höchstens drei Quellen jeweils 16 weitere Werte abrufen. Eine veränderte Präsentationsreihenfolge änderte die Ergebnisse nicht. Auf den Vögeln lag der Schüler mit 191 hinter der früheren Folge mit 193, der festen Zuteilung mit 197 und der besten Einzelquelle mit 200. Der Schwellenansatz select erzielte hier nachträglich 203. Er hatte auf den Türen lediglich 219 erreicht. Kein nachträglicher Austausch des Hauptwegs.

## N48 · Welche Quelle hat tatsächlich etwas verändert?

[Entscheidungen Türen](evidence/pt12/choice/fresh-diagnosis.json) · [Entscheidungen Vögel](evidence/pt12/choice/confirm-diagnosis.json). Für jeden Wechsel liegt die Zahl gewonnener und verlorener Treffer vor. Über die beiden Serien wurden 36 von 64 bisherigen Köpfen beibehalten, elf lokal revidiert und 17 anhand der Wirtswerte gewählt. Im Vergleich mit dem vier Urteile alten Ausgangsstand wurden bei den Türen 97 Antworten hinzugewonnen und sieben verloren. Bei den Vögeln waren es 85 Gewinne und 25 Verluste. Hier wirken auch die zusätzlichen Urteile. Der gleich teure Eigenunterricht ist die aussagekräftigere Kontrolle des Wirtsnutzens.

| Letzte direkte Auswahl | Türen | Vögel | Wirtswerte zusammen | Direkte Übernahmen im Verlauf |
|---|---:|---:|---:|---:|
| Eigener Kopf | 4 | 3 | 0 | – |
| Qwen3 | 1 | 1 | 272 | 6 |
| Phi | 0 | 0 | 384 | 1 |
| Granite | 1 | 2 | 288 | 5 |
| Gemma | 2 | 2 | 336 | 5 |

In einer nachträglichen Einordnung gilt ein Angebot als schwächer, wenn der Einzelquellenschüler bei dieser Aufgabe mit eigenem Urteilsbudget weniger Tests löste als der Kopf unmittelbar vor dem Wechsel. Diese Bewertung ist dem Schüler bei der Entscheidung unbekannt. Von zwölf solchen Wechseln behielt er zehnmal den Kopf, zweimal revidierte er lokal, nie übernahm er unmittelbar. Bei den beiden lokalen Revisionen zusammen fünf Gewinne und zwölf Verluste. Die zwölf Vergleiche sind kein Beweis, dass der Schüler beliebige schwache Wirte vorab erkennt. Der vor dem Wechsel bereits gute Schüler hat auch weniger Raum für Gewinne.

Beim [Entzug der Variation einer Quelle](evidence/pt12/choice/withdraw.py) bleibt der Platz im Verfahren erhalten. Alle Werte dieser Quelle werden auf null gesetzt. Das verändert auch Reihenfolge und Fragenauswahl. Ohne die Variation von Qwen3, Phi, Granite oder Gemma gelangen bei den Türen 217, 220, 227 oder 222 statt 241. Bei den Vögeln waren es 188, 188, 185 oder 189 statt 191. Alle Quellen neutralisiert ergaben 197 und 189. Insbesondere konnte Phi die Folgenutzung beeinflussen, obwohl kein endgültiger Kopf direkt Phi zugeordnet war. [Rohdaten Türen](evidence/pt12/choice/fresh-withdraw.json) und [Vögel](evidence/pt12/choice/confirm-withdraw.json).

## N49 · Abgekoppelte Selbstprüfung und Wachstum

Die [Nachprüfung](evidence/pt12/choice/review.py) bekommt den privaten Stand nach der Übernahme, keine Wirtsdaten. Sie bildet für jedes Gewicht und den Bias lokale Änderungen um ±1 und ±2 und prüft bei Bedarf bis zu vier weitere unterscheidende Eingaben. Nur bei Widerlegung wird ein Ersatz mit möglichst wenigen geänderten Vorhersagen auf dem für das Lernen zulässigen Bereich gewählt. Der ursprüngliche Stand bleibt separat. Werden alle übrigen zulässigen Eingaben gleich beurteilt, endet die Prüfung. Das kann gemeinsame blinde Flecken bestehen lassen.

Auf der Türserie erreichten zwei Mutationen 248 statt 241 Treffer mit elf Gewinnen und vier Verlusten. Den übrigen sechs Köpfen genügte der alte Stand. Die beste mögliche nachträgliche Auswahl aus den unveränderten 2.112 Vektoren käme selbst bei Kenntnis der Prüfung nur auf 246. Auf den Vögeln lag diese theoretische Grenze bei 229. Drei Mutationen und drei andere Revisionen erreichten dort 199 mit 20 Gewinnen und zwölf Verlusten. Ohne Mutation gab es 206 und beim eigenen Unterricht mit Nachprüfung 209. Die Bestätigung eines allgemeinen Mutationsvorteils scheiterte. Ein Teil der Aufgaben erfordert einen größeren Suchraum, ein anderer Teil scheitert bereits an der Auswahl innerhalb des vorhandenen Raums.

## N50 · Paket, Tests und Fehlergrenzen

[Windows- und Linux-Build](https://github.com/Griggelor/VibeWeights/actions/runs/53303715833) · [Paketprüfung](evidence/pt12/choice/package50.py). VibeWeights-PT12N50.zip hat lokal und auf beiden Plattformen 199.213 Bytes und SHA-256 `80ac15470f07494b8973409c3ebb5c23fa8ae9f8a36002f2b9f9e01d7edd7de9`. Das Paket bietet die gewählte Variante und die getrennte Nachprüfung für alle 16 Aufgaben. Python 3.12 genügt zur Inferenz. Die optionale Wiederholung des Lernens benötigt NumPy 2.3.5. Im Paket stehen Messwerte, keine Wirtsgewichte. Eine manuelle Lektion wirkt nur in der Sitzung. Die Zuordnung zu den Aufgaben bleibt extern.

Alle 16 Unterrichtsabläufe wurden mit den Aufzeichnungen wiederholt. Nach Entfernen der Messwerte, Prüfer, Unterrichts- und Auswahlmodule wurden im frischen Prozess alle 1.024 möglichen Kombinationen mit beiden gespeicherten Varianten verglichen. Das prüft Ausgabegleichheit, keine 1.024 korrekten Lösungen. Unter anderem wurden Abbruch, invalides Modell, eigener Unterricht und der Rückweg in N42 geprüft. Der Windows-Python-Einstieg wurde automatisiert ausgeführt, kein manueller Doppelklick und kein Strix-Halo-Leistungstest.

[3.375 PT11-Regressionen in 330,193 Sekunden](https://github.com/Griggelor/VibeWeights/actions/runs/53302689076), [PT12L/M](https://github.com/Griggelor/VibeWeights/actions/runs/53302689120), [N–N10](https://github.com/Griggelor/VibeWeights/actions/runs/53302689113), [N11–N18](https://github.com/Griggelor/VibeWeights/actions/runs/53302689109), [N19–N26](https://github.com/Griggelor/VibeWeights/actions/runs/53302689103), [N27–N34](https://github.com/Griggelor/VibeWeights/actions/runs/53302689132) und [N35–N42](https://github.com/Griggelor/VibeWeights/actions/runs/53302689089) bestanden am Kernstand. Keine weiteren Änderungen am Kern nach der Festlegung. Bei der ersten Implementierung der Entzugsdiagnose wurde ein Modell als Wörterbuchschlüssel verwendet. Der Lauf brach vor dem Ergebnis ab. Der Nachbau verwendet die Modellprüfsumme.

## N51 · Warum eine zweite Gegenfrage allein nicht reicht

Der [nachträgliche Vergleich](PT12N50_COUNTERFACTUAL.py) hält bis zu jeder Entscheidung die tatsächlichen Fragen und die erhaltenen Urteile fest. Bei einer Übernahme wird der gewählte Kopf mit dem dann besten lokalen Kandidaten verglichen. Bei einem Beibehalten wird der beste Kandidat unter Wirtspriorisierung ermittelt. Beide werden getrennt nach Neustart ausgewertet. Das sind einzelne Momentaufnahmen, keine unabhängigen Versuche und keine Vorhersage des späteren Lernergebnisses.

[Ergebnis](PT12N50_COUNTERFACTUAL.json). Nur fünf der 17 direkten Übernahmen waren besser als die im selben Moment verfügbare lokale Alternative. Zwölf waren schlechter. Dabei wurden über alle Zwischenstände 91 Einzelantworten gewonnen und 122 verloren. In acht der 36 Beibehaltungen stand überhaupt ein anderer Wirtsvorschlag zur Wahl. Sechsmal war das Beibehalten besser, zweimal schlechter. Die übrigen 28 Fälle waren keine wirksamen Vetos gegen eine andere Lösung.

Die [zusätzliche Aufnahmeprüfung](evidence/pt12/choice/gate.py) trennt zwei Aussagen. Dass der alte Kopf widerlegt ist, beweist noch keine Überlegenheit des vorgeschlagenen neuen Kopfes. Der Schüler reserviert deshalb bei Konflikt eine weitere Frage, die zwischen der eigenen Revision und dem Wirtsvorschlag unterscheidet. Bei fehlendem Budget oder fehlendem Urteil bleibt es bei der lokalen Revision. Alle Reihen wurden bereits ausgewertet, dieser Versuch ist explorativ.

| Versuch | Schalter / 256 | Bäume / 128 | Türen / 256 | Vögel / 256 |
|---|---:|---:|---:|---:|
| Selbst verteilt | 243 | 128 | 241 | 191 |
| Wirte nur für die Fragenauswahl | 212 | 124 | 207 | 182 |
| Zusätzliche Gegenfrage innerhalb von acht Urteilen | 217 | 120 | 227 | 196 |
| Gegenfrage bei bis zu zwölf Urteilen | 246 | 118 | 227 | 197 |

Der Verzicht auf jede direkte Übernahme verschlechterte den gesamten Lernpfad in allen vier Serien. Die unmittelbare lokale Alternative und ihr langfristiger Nutzen sind verschiedene Größen. Eine zusätzliche Gegenfrage half bei Vögeln, schadete bei Türen. Deshalb gehört N51 zum Forschungsnachweis auf GitHub und ist nicht im Paket aktiviert. [Türen](evidence/pt12/choice/fresh-gate.json) · [Vögel](evidence/pt12/choice/confirm-gate.json).

Im [abschließenden Nachbau](https://github.com/Griggelor/VibeWeights/actions/runs/53303925173) bestanden lokal und jeweils auf Windows und Linux 64 Modulprüfungen und 22 Prüfungen des Versuchsaufbaus einschließlich der Aufnahmeprüfung. Auf GitHub dauerten die zwei Testgruppen unter Linux 0,331 und 0,147 Sekunden und unter Windows 0,433 und 0,668 Sekunden. Kein Test übersprungen. Hinzu kamen die Wiedergaben, die separaten Prozesse und der bytegleiche Paketbau.

Nachbau ab Projektstamm in Bash, Python 3.12 mit NumPy 2.3.5.

```bash
set -e
export PYTHONPATH=.:src:tests
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
p=docs/evidence/pt12/choice
python -B -W error -m unittest test_explore12 test_splice12 test_intent12 test_clarify12 test_phrasing12 test_scope12 test_arena12 test_choice12
python -B -W error -m unittest discover -s "$p"
python -B -W error "$p/compare.py" switch tree fresh confirm
python -B -W error "$p/follow.py" switch tree fresh confirm
python -B -W error "$p/diagnose.py" fresh confirm
python -B -W error "$p/withdraw.py" fresh confirm
python -B -W error docs/PT12N50_COUNTERFACTUAL.py
python -B -W error "$p/gate_study.py" switch tree fresh confirm
python -B -W error "$p/package50.py"
```

## PT12N52 · Nächster entscheidender Versuch

Die Wirkung eines Kandidaten erst nach mehreren weiteren Lernschritten beurteilen. Lokale und fremd beeinflusste Alternative bei Streit zeitweilig parallel erhalten. Aus einem gemeinsamen Restbudget die nächsten unabhängigen Fragen kaufen und bei ausbleibender Bestätigung ohne erneuten Wirtskontakt zum gesicherten Stand zurückkehren. Die Folgen für bereits richtige Antworten vor jeder weiteren Übernahme schätzen. Einen bewusst falschen, später korrigierten Prüferentscheid einbeziehen. Gegen die beste Einzelquelle, den starken bisherigen fortlaufenden Schüler, rein lokalen Unterricht und sofortige Ersetzung antreten. Dauerhafte Auswahlregeln auf getrennten Aufgaben lernen und auf einer zuvor unbenutzten Serie prüfen. Erneute Auswertung dieser 16 Aufgaben zählt als Entwicklung. Neue Wirte erst einbeziehen, wenn ihr zusätzlicher Informationswert gegenüber einer eigenen Gegenfrage messbar ist.
