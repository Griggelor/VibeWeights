# PT11I · Wie entscheidet ein Kopf, was er als Nächstes lernt?

21. Dezember 2026 · [PT11H](PT11H_RESULTS.md) · [Leitlinie](LEARNING_CAPACITY.md) · [Entwicklungsjournal](DEVELOPMENT_LOG.md) · [Roadmap](ACTIVE_ROADMAP.md)

**Der Nutzen hängt von der Aufgabe ab.** Bei lückenhafter eigener Beobachtung bringen Beispiele des Partners 706 zusätzliche gemeinsame Treffer. Kehrt die alte Regel zurück, bringt der Zugriff auf frühere Stände 362. Bei der nichtlinearen Aufgabe bringen zusätzliche Neuronen 325. Jeder Vergleich umfasst 8.192 Prüfungen mit und ohne die jeweilige Möglichkeit.

**Die Köpfe können ihre Auswahl selbst erweitern.** Auf 16 weiteren Starts erreichen selbst zusammengesetzte Lernfolgen bei der nichtlinearen Aufgabe 4.273 gemeinsame Treffer gegenüber 4.010 mit festen Einzelwegen und 4.053 bei zufälliger Kombination. In den zwei anderen Lagen bleibt die feste Auswahl vorn. Ein allgemeiner Vorteil des erweiterten Angebots und der gelernten Wahlkorrektur ist offen. Der Weltbildkern blieb in beiden Reihen unverändert. Kein Übergang in die erste Klasse und keine produktive Freigabe.

## Was ein Kopf entscheiden kann

[Vorabplan I1–6](PT11I_PLAN.md) · [Unterricht](../scripts/lesson11i.py) · [Wahl](../src/vibeweights/choice11i.py) · [Hilfe](../src/vibeweights/aid11i.py) · [Archiv](../src/vibeweights/ledger11i.py)

1. **Weiterlernen.** Der eigene bisherige Kopf übt zweimal. Seine privaten Zusatzneuronen bleiben erhalten.
2. **Erinnern.** Jeder ältere eigene Stand kann mit seinen damaligen Gewichten und Zusatzneuronen zurückkehren. Die aktuelle Prüfung entscheidet, welcher davon antritt.
3. **Wachsen.** Ein neues radiales Neuron startet mit Gewicht null am überraschendsten freien Übungspunkt. Der Kopf lernt seine radialen Gewichte. Zwei Breiten stehen zur Wahl.
4. **Einen Spezialisten bilden.** Ein frischer Kopf mit eigener Identität übt unabhängig. Gewinnt er, bleibt der Elternstand im Archiv. Spätere Aktualisierungen führen die gewählte Identität fort. Es gibt je Rolle einen aktiven Stand. Eine dauerhafte Spezialisierung auf ein selbst entdecktes Teilproblem ist damit noch nicht belegt.
5. **Hilfe nutzen.** Ein Kopf erkennt eine schwach beobachtete Achse anhand der Streuung um null. Er fragt den anderen Kopf nach einem Beispiel mit starkem Ausschlag. Die eigene Lehrquelle bestätigt die Antwort. Erst danach entscheidet er, ob er das Training mit diesem Beispiel übernimmt. Ohne Lücke tritt eine fünfte eigene Übung an. Die Bitte folgt hier einer festen Messregel. Die Entscheidung über die Übernahme lernt aus späteren Erfahrungen.
6. **Erst sammeln.** Abwarten legt die vier eigenen Beispiele für eine spätere Übung zurück. Beim Wechsel in einen früheren Stand bleiben sie erhalten. Der nächste gewählte Trainingsweg verarbeitet und verbraucht sie.

Die zwei Rollen arbeiten auf zulässigen Tankständen wie in PT11G. Stable verwendet lineare Regeln. Split verringert pro Rolle die Variation einer anderen Achse. Return kehrt die Regel von A während Runde 17 bis 24 um. Xor verlangt Entscheidungen über Produkte zweier Koordinaten. Noise verfälscht während zehn Runden eine von fünf Übungsantworten je Kopf. Die Köpfe erhalten keine Lagekennung. Diese synthetische Umgebung liefert verlässliche Kontrollantworten, auch bei Noise.

### Wie die Wahl selbst lernt

Jeder Kopf vergleicht seine Vorschläge auf bis zu acht Kontrollfällen. Für jeden Weg merkt er sich, um wie viel schlechter oder besser seine Wahrscheinlichkeiten auf zwei danach aufgedeckten Fällen waren. Dieser bisherige Unterschied korrigiert die nächste Rangfolge, jüngere Beobachtungen zählen stärker. Ein neuer Weg kann ohne Vorgeschichte sofort gewinnen. Auch abgelehnte Vorschläge werden überprüft. Die spätere Prüfung trainiert die Wahl, ihre Antworten landen weder in den Übungsgewichten noch im Wahlfenster. Eine dritte, bis nach Trainingsende getrennte Prüfung misst das Ergebnis.

## I1–6 · Gemeinsame Leistung

[Einzeldaten](evidence/pt11/choice11i.json) · [Auswertung](../scripts/trial_choice11i.py) · [Gewonnene und verlorene Entscheidungen](evidence/pt11/review_choice11i.json)

16 neue PT11A-Starts je Reihe. Für jeden Start beantworten beide Köpfe dieselben 512 getrennten Prüfaufgaben. Ein gemeinsamer Treffer verlangt zwei richtige Entscheidungen am selben Eingang. Pro Lage zählen 16 × 512 Aufgaben. Die Lagen innerhalb einer Reihe verwenden gekoppelte Starts. Brier ist der mittlere quadratische Fehler der Wahrscheinlichkeiten beider Köpfe, kleiner ist besser. Die erste Tabelle zeigt ihn für Learned. Je Vergleich verlangen wir vorab einen positiven Saldo und mindestens neun Startsiege aus 16. Das ist ein Arbeitskriterium, kein Signifikanztest.

Learned bietet die sechs Wege mit Korrektur an. Raw wählt ohne Korrektur. Plain erlaubt nur Weiterlernen, Wachstum und Warten. Practice übt immer zweimal. Local ersetzt die Hilfe durch das eigene Zusatzbeispiel. Discard lässt beim Warten die gesammelten Beispiele fallen. Gleiche Zahl an Lehrantworten in jedem Verfahren. Nicht jede Antwort wird für eine Aktualisierung genutzt.

| Lage | Learned | Brier | raw | plain | practice | local | discard |
|---|---:|---:|---:|---:|---:|---:|---:|
| Stabil | 7.370 | 0,0478 | 7.327 | 7.462 | 7.439 | 7.391 | 7.302 |
| Lücken | 7.198 | 0,0542 | 7.127 | 6.052 | 5.948 | 6.492 | 7.074 |
| Rückkehr | 7.351 | 0,0487 | 7.268 | 6.831 | 6.928 | 7.374 | 7.326 |
| Nichtlinear | 4.062 | 0,2179 | 3.969 | 5.013 | 4.576 | 4.062 | 3.759 |
| Fehlantworten | 7.158 | 0,0569 | 7.177 | 7.357 | 7.262 | 7.167 | 7.220 |

In Klammern stehen die Startsiege von Learned. Die zweite Vergleichstabelle entfernt jeweils einen einzelnen Weg. Ohne Learn bleibt das Weiterüben mit einem Zusatzbeispiel möglich.

| Saldo (Siege) | raw | plain | practice | local | discard |
|---|---:|---:|---:|---:|---:|
| Stabil | +43 (10) | -92 (5) | -69 (4) | -21 (1) | +68 (9) |
| Lücken | +71 (10) | +1146 (16) | +1250 (16) | +706 (15) | +124 (10) |
| Rückkehr | +83 (10) | +520 (15) | +423 (14) | -23 (0) | +25 (11) |
| Nichtlinear | +93 (6) | -951 (2) | -514 (6) | +0 (0) | +303 (9) |
| Fehlantworten | -19 (7) | -199 (4) | -104 (9) | -9 (0) | -62 (7) |

| Saldo (Siege) | no_learn | no_recall | no_grow | no_spawn |
|---|---:|---:|---:|---:|
| Stabil | -16 (6) | -145 (4) | +57 (10) | -38 (2) |
| Lücken | -51 (5) | -50 (6) | -4 (6) | +32 (5) |
| Rückkehr | -40 (8) | +362 (13) | +36 (8) | -21 (6) |
| Nichtlinear | +122 (9) | -269 (6) | +325 (13) | -293 (6) |
| Fehlantworten | -5 (4) | -228 (3) | -22 (7) | -6 (6) |

Alle drei vorab festgelegten Einzelvergleiche für Hilfe, Erinnerung und Wachstum bestehen. Sammeln schlägt Verwerfen in vier Lagen, bei fehlerhaften Antworten kostet es 62 Treffer. Der neue Spezialist gewinnt keinen der fünf Vergleiche zuverlässig gegen seinen Ausschluss. Die allgemeine Überlegenheit der Wahl gegenüber Plain und Practice sowie der Korrektur gegenüber Raw verfehlt das Kriterium. Besonders deutlich wird das bei Xor. Innerhalb der vollen Wahl nützt Wachstum. Mit nur drei Wegen erzielt Plain zugleich 951 Treffer mehr als die volle Wahl. Die Effekte der einzelnen Wege lassen sich daher nicht addieren.

## Was wirklich übernommen wird

Je Lage 1.024 Wahlen bei Learned. Peer und Extra sind die zwei Ausprägungen des fünften Wegs. Ein Archivstand kann dieselben Gewichte wie der aktuelle Stand haben, etwa nach Warten. Die Wiederwahl zählt dann als Recall, auch wenn sie die Vorhersage unverändert lässt.

| Lage | learn | recall | grow | spawn | peer | extra | wait |
|---|---:|---:|---:|---:|---:|---:|---:|
| Stabil | 210 | 274 | 62 | 10 | 0 | 304 | 164 |
| Lücken | 139 | 266 | 55 | 9 | 390 | 0 | 165 |
| Rückkehr | 192 | 229 | 60 | 92 | 0 | 352 | 99 |
| Nichtlinear | 140 | 251 | 152 | 139 | 0 | 194 | 148 |
| Fehlantworten | 197 | 304 | 73 | 10 | 1 | 279 | 160 |

Anfragen zählen auch abgelehnte Angebote. Ein Kopfwechsel erfordert beim Erinnern eine andere Spezialistenidentität. Nachgeholt zählt zuvor gesammelte Beispiele, die in ein tatsächlich übernommenes Training einflossen, jedes einmal. Neuronen und Maximum beziehen sich auf die zuletzt aktiven Zustände der 32 Köpfe.

| Lage | Anfragen | Kopfwechsel durch Archiv | Nachgeholt | Neuronen | Maximum |
|---|---:|---:|---:|---:|---:|
| Stabil | 3 | 2 | 564 | 36 | 3 |
| Lücken | 1.024 | 2 | 616 | 24 | 3 |
| Rückkehr | 3 | 20 | 380 | 29 | 3 |
| Nichtlinear | 3 | 101 | 524 | 67 | 11 |
| Fehlantworten | 3 | 2 | 568 | 29 | 2 |

### Wo frühere Treffer verloren gehen

Die folgende nachträgliche Auswertung vergleicht auf identischen Abschlussaufgaben, welche gemeinsamen Treffer ausschließlich Learned erzielt und welche ausschließlich die Kontrolle erzielt. Die letzten zwei Spalten zeigen die gemeinsamen Treffer beider Verfahren nach Runde 24.

| Lage · Kontrolle | Gewonnen | Verloren | Saldo | R24 Learned | R24 Kontrolle |
|---|---:|---:|---:|---:|---:|
| Lücken · local | 924 | 218 | 706 | 7.133 | 6.452 |
| Rückkehr · no_recall | 703 | 341 | 362 | 6.729 | 6.829 |
| Nichtlinear · no_grow | 686 | 361 | 325 | 3.733 | 3.625 |
| Nichtlinear · plain | 592 | 1.543 | -951 | 3.733 | 4.641 |
| Stabil · no_recall | 225 | 370 | -145 | 7.307 | 7.504 |
| Fehlantworten · no_recall | 294 | 522 | -228 | 7.153 | 7.230 |

Während die Regel noch umgekehrt ist, liegt das Verfahren mit Archiv um 100 Treffer zurück. Acht Runden später liegt es 362 vorn. Der Vergleich zur stabilen Lage zeigt die Kosten einer voreiligen Rückkehr. Bei Xor erklären 1.543 verlorene und 592 gewonnene gemeinsame Entscheidungen den Abstand zu Plain. Aus den Endständen allein lässt sich der Fehler keiner einzelnen Wahl zurechnen.

### Hat die Korrektur direkt geholfen?

Hier bleibt der erreichte Zustand gleich. Wir vergleichen die getroffene Wahl mit der unkorrigierten Wahl auf genau diesem Stand, nur wenn beide auseinanderfallen. Gemessen wird auf den zwei späteren Fällen. Gewinn bedeutet mittlere Senkung des Brier-Fehlers. Nach Rundung auf zwölf Stellen gleich gute Prognosen zählen weder als besser noch als schlechter. Raw in der ersten Tabelle führt seinen eigenen Lernverlauf und beantwortet damit eine andere Frage.

| Wahlkorrektur | Geändert | Besser | Schlechter | Gewinn |
|---|---:|---:|---:|---:|
| I1–6 · Stabil | 435 | 185 | 206 | -0,0003 |
| I1–6 · Lücken | 417 | 185 | 189 | -0,0016 |
| I1–6 · Rückkehr | 433 | 212 | 201 | -0,0004 |
| I1–6 · Nichtlinear | 487 | 239 | 218 | 0,0048 |
| I1–6 · Fehlantworten | 456 | 206 | 199 | -0,0002 |
| I7 · Stabil | 552 | 286 | 240 | 0,0015 |
| I7 · Rückkehr | 516 | 260 | 239 | 0,0041 |
| I7 · Nichtlinear | 521 | 251 | 245 | 0,0030 |

In I1–6 ändert die Korrektur 2.228 von 5.120 Wahlen. 1.027 sind direkt besser und 1.013 schlechter. Die folgende Diagnose vergleicht jeden gewählten Weg mit Abwarten auf denselben zwei späteren Fällen. Die ersten sechs Zeilen stammen aus I1–6, Combo stammt aus I7. Die Wege werden in unterschiedlichen Situationen gewählt. Der hohe mittlere Gewinn der frischen Köpfe auf ausgewählten Runden belegt keinen dauerhaften Vorteil. Die Folgeeffekte der Warteschlange erscheinen erst im weiteren Verlauf.

| Gegen Warten | Gewählt | Besser | Schlechter | Gewinn |
|---|---:|---:|---:|---:|
| learn | 878 | 546 | 332 | 0,0049 |
| grow | 402 | 201 | 201 | 0,0013 |
| spawn | 260 | 155 | 105 | 0,0615 |
| recall | 1.324 | 441 | 466 | 0,0006 |
| peer | 391 | 261 | 130 | 0,0089 |
| extra | 1.129 | 742 | 387 | 0,0087 |
| combo | 1.101 | 664 | 437 | 0,0104 |

## I7 · Über das anfängliche Angebot hinaus

[Zusatzplan](PT11I_COMPOSITION.md) · [Programmvorschlag](../src/vibeweights/compose11i.py) · [Versuch](../scripts/trial_compose11i.py) · [Einzeldaten](evidence/pt11/compose11i.json) · [Diagnose](evidence/pt11/review_compose11i.json)

16 andere Starts. Beide Wachstumsbreiten treten einzeln an. L übt den bisherigen Kopf zweimal. G und W erweitern und trainieren die radialen Neuronen mit Breiten 0,35 und 0,8. Aus den späteren Vorteilen gegenüber Warten wählt der Kopf ein früher getestetes Präfix und einen Einzelschritt, um es zu verlängern. Selten geprüfte Folgen erhalten einen Erkundungsbonus. Auch verworfene Vorschläge können Grundlage einer neuen Folge werden. Die ganze Folge muss sich der normalen Wahl stellen.

**Beispiel aus Start 1221, Xor, Kopf A.** Runde 30 übernimmt LW, Runde 31 verlängert und übernimmt LWG, Runde 32 folgt LWGG. Auf den jeweiligen späteren Paaren beträgt der Vorteil gegenüber Warten −0,0026, +0,0422 und −0,0006. Die Schritte zeigen, wie ein Weg entsteht und wie sein Nutzen schwanken kann. Der Verlauf ist im erzeugten Journal 1221-xor.json nachvollziehbar.

Fixed finanziert nur Einzelwege. Random finanziert gleich viele Vorschläge mit derselben maximalen Länge wie Learned, wählt die Erweiterung aber zufällig. Die echte Arbeit kann unterschiedlich ausfallen. I7 hat andere Starts und trennt die beiden Wachstumsbreiten bereits bei den Kontrollen. Die Differenz zu I1–6 ist kein isolierter Effekt der Kombination.

| Lage | Learned | Brier | Fixed | Δ (Siege) | Random | Δ (Siege) |
|---|---:|---:|---:|---:|---:|---:|
| Stabil | 7.301 | 0,0467 | 7.328 | -27 (7) | 7.242 | +59 (10) |
| Rückkehr | 7.299 | 0,0472 | 7.361 | -62 (8) | 7.271 | +28 (8) |
| Nichtlinear | 4.273 | 0,1974 | 4.010 | +263 (9) | 4.053 | +220 (9) |

Die Zahl verschiedener Folgen zählt über alle Köpfe und Starts einer Lage. Je Verfahren mit Kombination stehen 992 Vorschläge pro Lage zur Verfügung. Die letzten drei Spalten zählen Wahlen nach Länge. Auf Xor erzeugen die Köpfe über alle Starts hinweg alle 117 möglichen Folgen der finanzierten Längen zwei bis vier. 103 verschiedene Folgen gewinnen mindestens eine Wahl.

| Lage · Suche | Verschiedene Angebote | Davon gewählt | Wahlen | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|---:|
| Stabil · learned | 115 | 97 | 351 | 91 | 118 | 142 |
| Stabil · random | 114 | 93 | 329 | 101 | 122 | 106 |
| Rückkehr · learned | 114 | 104 | 394 | 86 | 125 | 183 |
| Rückkehr · random | 114 | 95 | 381 | 104 | 143 | 134 |
| Nichtlinear · learned | 117 | 103 | 356 | 74 | 108 | 174 |
| Nichtlinear · random | 114 | 86 | 309 | 90 | 129 | 90 |

Der allgemeine Vorteil gegenüber Fixed und Random ist nicht belegt. Bei Xor besteht der Vergleich mit beiden. Für längere Folgen muss der Host mehr Arbeit finanzieren. Eine Integrationsprüfung führt 18 Schritte mit zwölf zusätzlichen Neuronen aus. Der Vorschlagsbaustein prüft auch längere Folgen und neu hinzugekommene Schritte. Die Köpfe ordnen angebotene Operationen neu an. Die Operationen selbst, die Bewertungsregel, die Autorisierung und die Beobachtungsform stammen weiterhin von außen.

## Kosten, Schutz und Rücknahme

Pro Kopf und Lauf 160 Übungsantworten, 64 Wahlantworten und 64 spätere Antworten. Das sind 576 Lehrantworten für beide Köpfe zusammen. Gerundete Mittelwerte pro Lauf über alle Lagen der jeweiligen Reihe. Wahl und Nachprüfung zählen einzelne Prognosen. Geübt zählt alle verarbeiteten Trainingsbeispiele einschließlich Wiederholungen und verworfener Kandidaten. Übernommen zählt nur die Trainingsarbeit der gewählten Wege. Archiv zählt unkomprimierte private Parameter einschließlich aller gespeicherten Zustände, ohne Belege und Verwaltungsdaten. Es handelt sich um logische Kosten ohne Prüfung und Wiederaufbau, keine Zeit- oder Byteangaben.

| Pro Lauf | Kandidaten | Wahl | Nachprüfung | Geübt | Übernommen | Archiv |
|---|---:|---:|---:|---:|---:|---:|
| I1–6 · learned | 1.376 | 10.848 | 764 | 2.836 | 382 | 849 |
| I1–6 · plain | 256 | 1.952 | 384 | 1.712 | 431 | 1.533 |
| I1–6 · practice | 64 | 488 | 128 | 512 | 512 | 594 |
| I1–6 · no_recall | 384 | 2.928 | 640 | 3.236 | 500 | 1.157 |
| I7 · learned | 1.438 | 11.332 | 1.016 | 3.852 | 657 | 2.972 |
| I7 · random | 1.438 | 11.332 | 1.016 | 3.656 | 591 | 2.708 |
| I7 · fixed | 1.376 | 10.848 | 892 | 2.573 | 381 | 870 |

Das Archiv verursacht den größten Teil der Wahlprognosen. Der Vergleich mit no_recall spart 7.920 von 10.848. Learned prüft in I7 gleich viele Kandidaten wie Random, verarbeitet aber durchschnittlich mehr Übungsbeispiele. Ein Vergleich bei exakt gleicher Rechenarbeit bleibt offen.

**Weltbildkern.** Das Training verändert nur private Kopien, lokale Versätze und radiale Beiträge. Der Host prüft die komplette gemeinsame Matrix und alle fünf ursprünglichen Köpfe. In 32 Starts blieben alle 32.768 kontrollierten Altentscheidungen unverändert. Das Archiv bindet Basis, Kontext, Revision, Ereignisse und alle privaten Zustände einschließlich inaktiver Stände. Empfangene Hilfe besteht aus einem bestätigungsbedürftigen Eingang. Die Anfrage kann eine Wissenslücke und das Angebot einen Extremwert verraten. Die Prüfung setzt einen vertrauenswürdigen Host mit separat verwahrten Belegen voraus. Wer dessen Belege ebenfalls ersetzen kann, kann das Archiv austauschen. Dies ist ein lokaler Modellversuch ohne Prozessisolation.

**Widerruf.** In Runde 18 bei A entfällt einmal die erste Übungsantwort, separat das spätere Prüfpaar. Wiederaufbau ab Stand 16 und frischer Unterricht müssen für jeden Fall exakt dasselbe vollständige Archiv erzeugen. B und frühere Zustände bleiben zwingend gleich. Der Entzug späterer Belege darf die Wahl in Runde 18 selbst nicht beeinflussen. Die Tabelle zählt geänderte Wahlen bei A und geänderte abschließende Einzelantworten gegenüber dem ursprünglichen Verlauf.

| Entzug | Fälle | Exakt | Andere Wahl | Betroffene Läufe | Andere Antworten A |
|---|---:|---:|---:|---:|---:|
| I1–6 · exercise | 80 | 80 | 79 | 19 | 318 |
| I1–6 · feedback | 80 | 80 | 212 | 36 | 860 |
| I7 · exercise | 48 | 48 | 166 | 25 | 1.030 |
| I7 · feedback | 48 | 48 | 391 | 39 | 1.767 |

Alle 256 Wiederaufbauten stimmen exakt. Der Entzug späterer Bewertungen ändert auch ohne direkte Gewichtsaktualisierung in I7 insgesamt 1.767 Abschlussantworten. Eine Löschung nur aus den Übungsdaten würde solche Abhängigkeiten übersehen.

## Nachrechnung

Die [zweite Implementierung](../tests/replay11i.py) startet mit den protokollierten PT11A-Basen und erzeugt Aufgaben, Angebote, spätere Urteile und Wahlen erneut. 944 Lernverläufe, 60.416 Wahlen, 314.816 nachgeprüfte Kandidaten und 966.656 einzelne Abschlussentscheidungen stimmen überein. Für reelle Werte gibt es numerische Toleranz. Die größte beobachtete absolute Abweichung der privaten Gewichte liegt unter 8 × 10⁻¹⁵. Die vollständige Neuberechnung einschließlich PT11A läuft zusätzlich im Hauptversuch. Die vier Evidenzdateien enthalten die zusammengefassten Einzeldaten und die Hauptberichte die Prüfsummen der Verläufe. Die vollständigen Journale entstehen lokal beim Lauf.

Python 3.12 im Repository, für jede Reihe ein neues leeres Journalverzeichnis. Der [GitHub-Test](../.github/workflows/pt11i.yml) prüft zusätzlich die Tabellen und die [Diagnose](../tests/diagnose11i.py).

```bash
export PYTHONPATH=src
python -m unittest discover -s tests -p 'test_*11*.py'
python tests/check_tables11i.py
out=$(mktemp -d)
for trial in choice11i compose11i
do
  dir="$out/$trial"
  ref="docs/evidence/pt11/$trial.json"
  python "scripts/trial_$trial.py" --journal-dir "$dir" > "$out/$trial.json"
  cmp "$out/$trial.json" "$ref"
  python tests/replay11i.py --journal-dir "$dir" --report "$ref"
  python tests/diagnose11i.py --journal-dir "$dir" --report "$ref" > "$out/review_$trial.json"
  cmp "$out/review_$trial.json" "docs/evidence/pt11/review_$trial.json"
done
```

**Offen für PT11J.** Kann ein Kopf aus den Folgen seiner eigenen Entscheidungen lernen, wann er eine größere Auswahl prüfen sollte und wann ihm mehr unabhängige Belege fehlen? Den Nutzen über mehrere Runden messen. Vergleich bei gleicher Rechenarbeit, mit erneuter Erkundung zuvor erfolgloser Wege und unverändertem Schutz der gemeinsamen Basis.
