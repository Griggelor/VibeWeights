# PT12L und M · Welche Hilfe braucht eine abgekoppelte Regel?

1. Januar 2027 · [Ausgang](https://github.com/Griggelor/VibeWeights/commit/19e11af7dfd8c6bf3e4baafa48a503aa2bde9ae5) · [Plan und Ergänzungen](PT12L_PLAN.md) · [Blockversuche](evidence/pt12/blocks/PLAN.md) · [Daten](evidence/pt12/guard/) · [Nachprüfung](evidence/pt12/selection/) · [Nächste Schritte](BACKLOG.md#nächste-arbeitspakete)

**Entscheidung.** Der Symbiont kann vollständige, überwiegend fehlerhafte Lehre zur Auswahl einer wiederverwendbaren Verknüpfung nutzen, wenn ein verlässlicher externer Prüfer Rückfragen beantwortet. Die korrekte Verknüpfung muss in der angebotenen Familie erreichbar sein. Zwei echte Qwen3-Blöcke liefen nach dem Abkoppeln. Auf der gewählten Teilaufgabe brachten sie keinen Vorteil gegenüber günstigen Kontrollen. Keine Übernahme in die Population.

Der Projektinitiator setzt das Ziel der selbstständigen Übertragung ganzer Fähigkeiten. ChatGPT und drei Agenten entwickelten im Forschungszweig getrennt Ausdruckssuche, Blockversuch, Lernkontrolle und Gegenproben. Der Schüler wählt Eingaben, Verknüpfungen und Gewichte. Menschen und Entwicklungssystem liefern Dezimaldarstellung, mögliche Bausteine, Lern- und Prüfverfahren sowie den Rückmeldekanal. Sämtliche Resultate betreffen Laboraufgaben. Weltbildkern, aktive Population und ursprüngliche Wirtsgewichte blieben unverändert.

## L · Wann muss ein Lernversuch abgebrochen werden?

[Code](../src/vibeweights/guard12.py) · [Versuch](evidence/pt12/guard/guard_study.py) · [Rohdaten](evidence/pt12/guard/guard.json)

Die alte Konsole setzte die letzte Vermutung auch dann als C, wenn mehrere Möglichkeiten offen waren. Bei der Addition der letzten drei Stellen blieb nach 21 Fragen genau ein Vorschlag. Er lieferte für 12050 und 99 den Wert 12149 statt 149. Im neuen Pfad braucht der Schüler einen eindeutigen Vorschlag, eine berechenbare Antwort auf jede Gegenprobe und acht positive Urteile. Die Prüfungen dürfen den Vorschlag nicht verändern. Eine Ablehnung oder ein Abbruch lässt die vorherige Regel bestehen.

| Zehn Durchgänge je Lage | Falsche Vorschläge vorher | Falsche Übernahmen nach Kontrolle |
|---|---:|---:|
| Erstes Lehrurteil umgekehrt | 10 | 0 |
| Regelwechsel nach dem Unterricht | 10 | 0 |
| Abschneiden nach drei Stellen | 10 | 0 |
| Multiplikation außerhalb der linearen Familie | 10 | 0 |
| Nur zwei Lehrfragen | 10 | 0 |
| Abschneiden erst nach zwölf Stellen | 10 | 10 |

Bei wahrer Lehre blieben 10/10 richtige Vorschläge erhalten. Ein absichtlich falsches erstes Kontrollurteil stoppte auch 10/10 richtige Vorschläge. Alle 30 bisherigen Qwen3-Teilstichproben nach je acht lokalen Beispielen und bis zu acht Lehrurteilen erhielten die Bestätigung. Ihre Vorschläge bestanden je 192 Aufgaben nach einem Neustart.

**Reichweite.** Die letzte Tabellenzeile zeigt die Grenze der Erstkontrolle. Für die manuelle Regel C verlangt die Konsole daher vor der ersten Anwendung jeder Stellenzahl drei zusätzliche Stichproben. Eine erste Fassung zählte bereits eine einzige Aufnahmekontrolle dafür. Ein unabhängiger Prüfer fand eine Gegenregel, die nur bei zwei positiven einstelligen Zahlen abweicht. Beide kurzen Aufnahmekontrollen enthielten eine Null. Die neue Paketprüfung reproduziert das Beispiel und verhindert die Ausgabe nach einem Veto. Die Tabelle misst die Aufnahme vor dieser separaten Nutzungsprüfung. Ein endlicher Test garantiert keine allgemeine Gleichheit. Bei manueller Lehre kann derselbe Mensch beide Phasen bewerten. Die Fragen bleiben getrennt, die Fehler der Person können korrelieren.

## M · Von ganzen Antworten zur Verknüpfung

[Suche](../src/vibeweights/compose12.py) · [Vergleiche](evidence/pt12/guard/transfer.py) · [Ergebnisse](evidence/pt12/guard/transfer.json) · [Budgetversuch](evidence/pt12/guard/budget.py) · [480 Verläufe](evidence/pt12/guard/budget.json)

Die Suche kombiniert die Operanden und Konstanten 0 bis 3 mit bis zu zwei Operationen aus Addition, Multiplikation, absoluter Differenz, Minimum und Maximum. Die Auswahl erfolgt ohne Aufgabenname. Diese Sprache ist vorgegeben. Neu ist das Lernen von Verknüpfungen auf ganzen Zahlen. Der Ausdruck bleibt nach Entfernung der Lehrdaten ausführbar. Bei 24 sauberen synthetischen Beispielen gelangen Produkt, Quadrat plus zweiter Operand, Abstand und 3a+b in je einer Stichprobe vollständig. Direkte affine Anpassung und die PT12I-Zelle lösten davon nur 3a+b vollständig. Bei der Summe zweier Kuben enthielt sich die exakte Suche. Das zeigt keine eigenständige Erfindung der Grundoperationen.

Bei Fehlern dienen ganze Antworten als Stimmen für Vermutungen. Ein Prüfer bestätigt oder verwirft jeweils nur eine vom Schüler gewählte Antwort. Alle Bestätigungsbits in den automatischen Versuchen stammen aus einer **externen mathematischen Referenz**. Die acht abschließenden Kontrollen dürfen keine weitere Suche auslösen. Pro Durchgang werden 192 andere Aufgaben mit 7, 13 und 31 Stellen in einem isolierten Prozess bewertet. Die fünf Reihenfolgen je Wirt verwenden dieselben drei [PT12I-Aufzeichnungen](PT12I_RESULTS.md). Es sind keine unabhängigen neuen Wirtsläufe.

### 3a+b ohne vorgegebene Spalten

Bei 96 ganzen Aufgaben gab es 6, 4 bzw. 19 korrekte Antworten der drei Wirte. Ohne Rückfragen lösten eine reine Stimmenwahl und das affine Modell je 2/3 Wirte vollständig. Der exakte Ausdrucksvergleich und die PT12I-Zelle enthielten sich bei allen dreien. Mit maximal acht binären Lehrurteilen und danach bis zu acht Kontrollurteilen ergab sich folgendes Bild.

| Ganze Wirtsantworten | Feste Fragenfolge | Adaptive Trennung | Gezielte Prüfung des führenden Vorschlags | Gleiche gezielte Suche ohne Stimmen |
|---:|---:|---:|---:|---:|
| 8 | 0/15 | 3/15 | 8/15 | 0/15 |
| 16 | 2/15 | 4/15 | 10/15 | 0/15 |
| 32 | 5/15 | 8/15 | 11/15 | 0/15 |
| 96 | 14/15 | 15/15 | 15/15 | 0/15 |

Jeder Erfolg bedeutet 192/192 richtige Antworten. Alle übrigen Durchgänge der Tabelle enthielten sich. Bei Addition lösten in dieser Reihe alle drei Verfahren mit Wirtsstimmen bereits ab acht Beispielen 15/15 Durchgänge. Die Reihenfolgen haben die Seeds 12060 bis 12064. Der erste Methodenvergleich mit den Seeds 0 bis 4 ist separat in transfer.json dokumentiert.

**Kosten.** Die gezielte Variante bevorzugt eine Frage, bei der möglichst wenige Alternativen die Vorhersage des Führenden teilen. Sie untersucht bis zu vier informative Eingaben je Schritt. Bei 96 Beispielen für 3a+b prüfte sie über die 15 Läufe 11.113 Tabelleneinträge und brauchte 20 binäre Lehrantworten. Die breite Trennsuche prüfte 1.083.634 Einträge und brauchte 55 Lehrantworten. Beide erhielten 120 weitere Prüfantworten. Die Differenz von knapp 99 % gilt nur für die gezählten Vergleiche bei der Fragenwahl. Aufbau der Antworttabelle, Speicher, Zeit und gesamte Inferenz sind darin nicht enthalten.

**Nachträgliche Gegenprüfung.** [Audit](evidence/pt12/selection/linear_audit.py) und [Ausgabe](evidence/pt12/selection/linear_audit.txt). In den ersten 15 Achterstichproben gelang die Übertragung genau in den acht Fällen mit mindestens einer richtigen Wirtsantwort. Bei 96 weiteren Reihenfolgen aus den gleichen Archiven (12070 bis 12101 je Wirt) wiederholte sich das Muster mit 49/49 Erfolgen bei mindestens einem Treffer und 0/47 ohne Treffer. Eine engere Suche unter 25 linearen Funktionen erreichte denselben Erfolg mit 449 statt 456 Lehrurteilen. Beide benötigten zusätzlich 392 Kontrollurteile. Keine Überlegenheit der breiteren Suche auf dieser linearen Aufgabe. Die Kontrollgruppe ohne Wirtsstimmen hat dieselben Eingaben, aber keine Information aus den Antworten.

**Weniger Wirtskontakte.** [Simulation](evidence/pt12/selection/stopping.py) und [Abrechnung](evidence/pt12/selection/stopping.txt). Bei gleicher Reihenfolge nach 8, 16, 32 oder 96 Antworten nur nach Mehrdeutigkeit fortfahren. Für 3a+b reichten so in der gezielten Variante 512 statt 1.440 abgerufene Wirtsantworten für 15/15 Erfolge. Die 15 Läufe stoppten 8, 2, 1 und 4 Mal auf den jeweiligen Stufen. Zusätzliche Lehrurteile stiegen von 20 auf 164, weitere Kontrollen blieben bei 120. Die gezählten Vergleiche stiegen von 11.113 auf 179.421. Die Simulation nutzt aufgezeichnete verschachtelte Stichproben und zählt bei jedem Neustart alle Rückfragen erneut. Welcher Weg günstiger ist, hängt von den tatsächlichen Kosten einer Wirtsantwort und einer Rückmeldung ab.

## M3 und M3b · Echte Blöcke nach dem Neustart

[Ausführung](evidence/pt12/blocks/probe.py) · [Lauf 1](https://github.com/Griggelor/VibeWeights/actions/runs/53209799277) · [Lauf 2](https://github.com/Griggelor/VibeWeights/actions/runs/53210121135) · [Rohdaten 1](evidence/pt12/guard/blocks.json) · [Rohdaten 2](evidence/pt12/guard/blocks_sum.json)

Zwei CPU-Läufe mit Qwen3-0.6B, Revision c1899de289a04d12100db370d81485cdf75e47ca, PyTorch 2.10.0, Transformers 4.57.1. Die ersten beiden Originalblöcke mit je 15.730.944 Parametern und zehn Embedding-Zeilen wurden isoliert. Im privaten Pfad sind die zwei Ziffern die einzigen Eingabetokens. Der vollständige Wirt beantwortet separat formatierte Textaufgaben. Auf 70 Lehrpaaren stimmten die Grenzzustände des abgeschnittenen Abschnitts exakt mit dem Wirtspräfix für dieselben Zifferntokens überein. Nach Entfernung des vollständigen Modells startete ein neuer Prozess aus 127.909.656 Byte lokaler Block- und Leserdaten. Alle geprüften Entscheidungen der echten Pfade einschließlich Überbrückung stimmten mit denen vor dem Neustart überein. Das Teilmodell enthält Originalgewichte. Es wird nicht mitgeliefert.

Im ersten Lauf ergab die erzwungene binäre Antwort 35/65 richtige Urteile. In der zweiten, explorativen Runde lieferte der Wirt alle 66 vollständigen Summen richtig. Die Umgebung leitete das Übertragsbit aus der Summe ab. 160 logische Anfragen pro Lauf konnten über identische Eingaben geteilt werden. Der zweite Lauf verwendete 225 Vorwärtsdurchläufe mit 9.279 verarbeiteten Token für die Antworten gegenüber 1.365 Token im ersten. Die Präfixprüfung und die Arbeit der Leser kommen hinzu. Ablauf im Skript bis zur Neustartbestätigung rund 59,8 bzw. 70,9 Sekunden einschließlich Laden. Kein Geschwindigkeitsvergleich.

| 32 Lehrpaare im zweiten Lauf | Feste Fragen, lokal / Ketten | Aktive Fragen, lokal / Ketten |
|---|---:|---:|
| Eingang ohne Block | 21 / 7 | 21 / 5 |
| Erster echter Block | 23 / 11 | 22 / 10 |
| Erste zwei echte Blöcke | 18 / 0 | 22 / 9 |
| Ein Zufallsblock | 24 / 16 | 23 / 16 |
| Zwei Zufallsblöcke | 25 / 30 | 23 / 16 |
| Privates lineares Neuron auf den Ziffern | **26 / 39** | **30 / 128** |

Nenner sind 30 zurückgehaltene Ziffernpaare und 128 daraus zusammengesetzte achtstufige Übertragsfolgen. Die Ketten prüfen alle Überträge gemeinsam. Sie sind keine unabhängigen neuen Grundaufgaben. Beide Reihenfolgen eines Paares bleiben im selben Teil. Die aktiven Fragen beruhen auf Uneinigkeit aller sechs Leser einschließlich der Zufallsblöcke. Der isolierte Beitrag der echten Blöcke zur Fragenwahl ist offen. Der vorab geforderte Vorteil der echten Abschnitte ist verfehlt. Beim festen Plan lag selbst ein Zufallsblock vor dem echten. Ein bloßer Leistungsabfall beim Überbrücken belegt eine Abhängigkeit des Lesers, noch keinen Nutzen gegenüber eigener Rechnung.

## Ein eigener, verdichteter Lernkopf

[Nachrechnung](evidence/pt12/guard/check_blocks.py) · [Neuron und Verdichtung](../src/vibeweights/carry12.py)

Der private lineare Vergleichsleser lernte direkt aus den 32 aktiv ausgewählten Urteilen des zweiten Laufs. Eine unabhängige Rechnung löst die Ridge-Gleichungen mit exakten Brüchen. Bei zwei Beispielen kippt ein Grenzfall (4,5) allein durch Rundung. Das Skript meldet diesen Unterschied und bricht bei Abweichungen abseits exakter Gleichstände ab. Mit 32 aktiven Beispielen stimmten die Entscheidungen überein. Eine Suche nach kleinen ganzzahligen Gewichten erhielt die Funktion für alle 200 zulässigen Kombinationen aus zwei Ziffern und eingehendem Übertrag. Das Ergebnis sind drei vorzeichenbehaftete Bytes mit den Werten 1, 1 und −9 bei strikt positiver Aktivierung. Die Laufzeitumgebung stellt die beiden Zahlen und die Addition des eingehenden Übertrags zum zweiten Eingang bereit. Die drei Bytes sind nur die Koeffizienten.

Diese günstige Kontrolle erreichte 200/200. Bei fester Auswahl mit 32 Beispielen gelangen 186/200. Eine separate Auswahl nahe der Entscheidungsgrenze auf den 66 beobachteten Paaren erreichte ebenfalls 200/200. Bereits die Extrembeispiele (0,0) und (9,9) genügen mit exakter Rechnung bei diesem speziellen Aufbau. Das Ergebnis ist stark durch Symmetrie und die Darstellung begünstigt. Die 200 Kombinationen umfassen auch bekannte Paare. Dies ist ein vollständiger Funktionstest, keine unabhängige Generalisierungsquote. Der Kopf entstand aus Antworten. Eine Verdichtung der internen Qwen-Blöcke in drei Bytes wurde weder versucht noch nachgewiesen. M4 mit selektivem Entzug eines nützlichen Blocks bleibt offen.

## Reproduktion und Übergabe

[Implementierung](https://github.com/Griggelor/VibeWeights/commit/90a1d4f629edd491730090cf08d796897fcd48fe) · [Korrektur der Erstnutzung](https://github.com/Griggelor/VibeWeights/commit/9218620894af814e55a5119f2e81769064203b93) · [Workflow](../.github/workflows/pt12-reason.yml)

Lokal unter Python 3.12.16 mit NumPy 2.3.5. Ab Projektwurzel für die unveränderte Auswertung ohne erneute Wirtsanfragen ausführen.

```bash
export PYTHONPATH=.:src:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B -W error -m unittest test_symbiont12 test_host_choice12 test_induce12 test_discover12 test_auxiliary12 test_reason12 test_practice12 test_carry12 test_guard12 test_abstain12 test_compose12
for f in test_exams test_splits verify package
do
  python -B -W error docs/evidence/pt12/reason/$f.py || exit 1
done
for f in guard_study transfer budget check_blocks
do
  python -B -W error docs/evidence/pt12/guard/$f.py || exit 1
done
python -B -W error docs/evidence/pt12/selection/linear_audit.py
python -B -W error docs/evidence/pt12/selection/stopping.py
```

[Anleitung](evidence/pt12/reason/Anleitung.txt). Das Paket VibeWeights-PT12M.zip hat 50.195 Byte, SHA-256 `4433c7ff7821d08d789e1e2513df16d251f181ea5e9c596d5b28d09b378be486`. Es enthält den früheren Unterricht, einen ausgewählten Transfer aus acht ganzen Qwen3-0.6B-Antworten (eine korrekt, zwei zusätzliche Lehrurteile, acht Kontrollurteile), den eigenen Übertragskopf und eine manuelle Lektion. Ohne die beiden Unterrichtsdateien prüft der Paketbau in frischen isolierten Prozessen 1.944 Antworten auf ganze Aufgaben und 200 Übertragsentscheidungen. Die manuelle Regel C bleibt eine lineare Ziffernzelle. Die neue Verknüpfung D demonstriert die Ausdruckssuche.

### Teststand

- Lokal bestanden 56 PT12-Modultests, fünf Prüfungen des Aufgabengenerators und drei Prüfungen der Trennung. Die unveränderte PT12I/K-Wiedergabe reproduzierte drei Archivstände, zwei Wiederholungen und 90 Übungsverläufe. Die neuen Studien wurden erneut unter geändertem Hash-Seed mit identischen JSON-Daten ausgeführt. Beide ergänzenden Auswertungen unter selection wiederholten sich bytegleich.
- [Windows und Ubuntu](https://github.com/Griggelor/VibeWeights/actions/runs/53210840119) bestanden auf dem korrigierten Paketstand 92186208 jeweils dieselben 64 Tests, die Wiedergaben und den Paketbau. 56 Modultests liefen in 3,594 bzw. 3,190 Sekunden. Beide ZIP-Prüfsummen stimmen mit der lokalen überein. Das Archiv wurde unter Python isoliert geprüft. Eine manuelle Ausführung der Windows-Batchdatei wurde nicht beobachtet.
- [PT11 und Studio](https://github.com/Griggelor/VibeWeights/actions/runs/53210710193) auf dem Bibliotheksstand 90a1d4f6 bestanden mit 3.375 PT11-Tests in 260,066 Sekunden sowie separatem Studio- und Browserlauf. Der erste lokale Verbindungsversuch beim Studiostart lag vor der Bereitschaft, die nachfolgenden Browserprüfungen liefen durch. Die optionale Übernahme einer älteren Studio-Datei entfiel beim Neuaufbau. Die anschließende Korrektur betraf nur die PT12-Konsole, deren Anleitung und Paketprüfung. Keine Änderung der geprüften Bibliotheksmodule.
