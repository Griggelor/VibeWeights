# PT11GM · Was bleibt, wenn die Spender fehlen?

[Vorabplan](PT11GM_PLAN.md) · [Gemeinsamer Kopf](../src/vibeweights/fused11gm.py) · [Übertragung](../scripts/fused11gm.py) · [Tests](../tests/test_fused11gm.py) · [Rohdaten](evidence/pt11/social11gf/fused11gm.json) · [Nachrechnung](evidence/pt11/social11gf/verify_gm.py)

**Nach lokalem Weiterlernen übertrifft der gemeinsame Kopf alle festgelegten Kontrollen in beiden Welten.** Auf 3.072 neuen Dreieraufträgen löst er bei übereinstimmenden Regeln 717 und bei abweichenden Regeln 505 mehr als der gleich weit fortgebildete Empfänger allein. Der isolierte Anwendungsprozess braucht weder Spender noch den Fachverbund. Für eine spätere gezielte Rücknahme bleibt ein eigener Verwaltungsstand nötig.

| Bedingungen | Lokal | Nur A | Nur B | Einfaches Mittel | Zuordnung vertauscht | Integriert |
|---|---:|---:|---:|---:|---:|---:|
| Passend, sechs eigene Beispiele | 985 | 1.333 | 1.358 | 1.775 | 974 | 1.652 |
| Passend, zwölf eigene Beispiele | 1.286 | 1.718 | 1.704 | 1.983 | 1.241 | 2.003 |
| Abweichend, sechs eigene Beispiele | 985 | 1.222 | 1.215 | 934 | 991 | 1.434 |
| Abweichend, zwölf eigene Beispiele | 1.286 | 1.561 | 1.571 | 1.091 | 1.239 | 1.791 |

Jede Zeile umfasst dieselben 128 neuen Starts. Die Zahl der eigenen Beispiele gilt pro Tätigkeit. Nur drei zugleich richtige Entscheidungen lösen den Auftrag. Die Anwendungen vor und nach dem zusätzlichen Unterricht sind gepaart. Die gesamte Weiterentwicklung ist bereits festgelegt, bevor die Prüfung geöffnet wird.

- Bei passenden Regeln liegt der gewichtete Verbund zuerst 123 hinter dem einfachen Mittel und später 20 vorn. Der spätere Vergleich ergibt 60 Startsiege, 41 Niederlagen und Differenzen von −5 bis +4. Gegen lokal gewinnt der Kopf 850 und verliert 133 zuvor richtige Dreieraufträge, mit 122 gewonnenen und einem verlorenen Start.
- Bei einer abweichenden Regel je Geber liegt der Kopf nach dem Weiterlernen 700 Aufträge vor dem Mittel. Gegen lokal gewinnt er 616 und verliert 111, mit 120 gewonnenen und fünf verlorenen Starts.
- Auf 3.072 getrennten Einzelproben steigt der Ertrag gegenüber dem weitergelernten lokalen Kopf von 2.313 auf 2.650 bzw. 2.553. Das sind 425 neue und 88 verlorene Treffer bzw. 314 neue und 74 verlorene. Der Nettoerhalt bedeutet keine Garantie für einzelne Antworten. Beim Übergang von sechs auf zwölf eigene Beispiele kippen auch beim integrierten Kopf 206 bzw. 231 zuvor richtige Dreieraufträge, während er 557 bzw. 588 neue löst.

## Übertragung und Anwendung

Das Ziel, Beiträge ohne die Spender gemeinsam anzuwenden und später einzeln zurückzunehmen, stammt vom Projektinitiator. ChatGPT und die beteiligten Agenten entwarfen die Aufgaben, den Operator und die Gegenproben. Zwei auf [GH](PT11GH_RESULTS.md) beruhende Geber trainieren getrennt sechs Fachköpfe und je einen eigenen lokalen Kopf aus insgesamt 792 bezahlten Einzelentscheidungen je Geber. Sie lernen alle vier Tätigkeiten. Beide geben je drei gewichtete Koeffizientenzeilen heraus. Zwei Tätigkeiten überlappen. In der zweiten Welt kehrt jeder Geber für eine zufällig gewählte seiner drei gelieferten Tätigkeiten die zugrunde liegende Regel um.

Der Empfänger sieht die sechs gelieferten Zeilen, keine fremden Unterrichtsfälle. Sein eigener Unterricht umfasst zuerst 24 und dann weitere 24 Entscheidungen. Pro Tätigkeit entstehen 432 disjunkte Neuner-Vektoren für fremdes und eigenes Lernen sowie die Prüfung. Beide Lieferungen und der gesamte Unterricht werden auch den Kontrollen angerechnet. Beim einfachen Mittel zählen die auf einheitliche Länge gebrachten Richtungen der verfügbaren Quellen und des lokalen Kopfs gleich. Die vertauschte Kontrolle verschiebt die drei Zuordnungen jedes Pakets zyklisch.

Die Übernahme rechnet je Tätigkeit die lokal ermittelte Gewichtung aus GH in eine gemeinsame lineare Matrix ein. Die vier resultierenden Zeilen enthalten zusammen 36 ganzzahlige Koeffizienten. Ihr Skalarprodukt mit den sichtbaren Merkmalen entscheidet über jede Teilfrage. Für diese linearen Köpfe ist das Zusammenfassen exakt. Der Vorteil gegenüber lokalem Lernen entsteht durch die eingebrachten Gewichte und ihre Ausrichtung. Das Zusammenfassen selbst ändert keine Entscheidung gegenüber dem entsprechenden laufenden Verbund.

Ein separates temporäres Verzeichnis enthält nur die Standardbibliotheksimplementierung des Kopfes und einen kurzen Starter. Python läuft mit `-I -S` ohne Projektinstallation und zusätzliche Pakete. Der isolierte Kandidat erhält ausschließlich seinen Kopf mit Prüfsumme und die Eingaben. Ein weiterer Prozess prüft die Kontrollen. Keine erkennbare Startnummer, Prüfantwort, Gewichtsquelle, Unterrichtsfolge oder Eingabekopie wird zur Entscheidung benötigt.

| Median der Nutzbytes nach Fortlernen | Lieferungen zusammen | Verwaltungsstand | Anwendungskopf |
|---|---:|---:|---:|
| Passend | 499 | 726,5 | 321 |
| Abweichend | 498,5 | 726 | 310 |

Die Bytezahlen gelten für kanonisches JSON ohne Programmcode, externe Hostbestätigungen oder Arbeitsspeicher. Bei Verwendung beider Stände fallen beide Speicherbeträge an. Der Anwendungsprozess braucht nur die gemeinsame Matrix. Die Empfängerkennung ist zufällig und von konstanter Länge. Sie enthält keine Aufgabeninformation.

## Entzug und Grenzen

Nach eigenem Fortlernen und Rücklesen des Verwaltungsstands nimmt der Versuch A und B getrennt zurück. Eine dritte Kopie entfernt den stärksten Koeffizienten von A in einer der überlappenden Tätigkeiten und die Zuständigkeit von B für die andere. In allen 768 Fällen stimmen die verbleibenden Komponenten und der Anwendungskopf mit einem getrennt aufgebauten Verlauf überein. Bei der isolierten Anwendung ergeben sich dieselben Antworten. Die Bestätigung bindet die Lieferbytes an Quelle, Herkunft, aktuelle Empfängerversion und zugelassene Tätigkeiten. Der äußere Host bleibt dafür verantwortlich, tatsächlich die aktuelle Version zu bestätigen und Herkunftsangaben zu prüfen.

Die drei Aufgaben eines Auftrags erfordern drei getrennte richtige Ausgaben. Die Versuche belegen keine neu entstandene fachliche Wechselwirkung innerhalb einer einzelnen Frage, keine Ausrichtung fremder Merkmalsräume und keinen Austausch zwischen beliebigen Sprachmodellen. [GJ](PT11GJ_RESULTS.md) prüft einen anderen Operator für die Spezialisierung. Im vorliegenden Versuch werden GH-Gewichte übertragen. Sinnvoll ist als Nächstes eine unabhängige Prüfung, bei der dieselbe Entscheidung Informationen mehrerer Teilkompetenzen benötigt. Weltbildkern und aktive Population sind unberührt.

## Nachbau und Tests

`single` und `triple` sind Trefferfelder je Arm. Bit j von rechts ab null bezeichnet den einzelnen Prüffall oder den vollständigen Dreierauftrag. `bytes` enthält die beiden Liefergrößen, Verwaltungsstand und Anwendungskopf. `nested` nennt die beiden Tätigkeiten und den entfernten Koeffizientenindex. Die [Standardbibliotheksprüfung](evidence/pt11/social11gf/verify_gm.py) verwendet [verify_gh.py](evidence/pt11/social11gf/verify_gh.py), rekonstruiert beide Lieferungen, die lokalen Gewichte und die Antworten nach den drei Entzügen.

```sh
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python -B -W error -m unittest test_specialists11gh test_guard11gh test_branches11gj test_fused11gm test_guard11gg2 test_guard11gk
set -o pipefail
PYTHONHASHSEED=122 python -B -W error scripts/fused11gm.py | cmp docs/evidence/pt11/social11gf/fused11gm.json -
python -I -B -W error docs/evidence/pt11/social11gf/verify_gm.py
python -I -O -B -W error docs/evidence/pt11/social11gf/verify_gm.py
```

Der erste Lauf dauerte 9,757 s. Bei der Integration fiel auf, dass Python bei einem Wertvergleich eine ganze Zahl, einen gleichwertigen Wahrheitswert und eine entsprechende Gleitkommazahl gleichsetzt. Sechs gezielte Mutationen reproduzierten das bei den Neustarts von GH, GJ und GM. Alle drei vergleichen jetzt die kanonischen Bytes. Die unveränderten Gegenproben bestehen. Auf Python 3.12.16 mit NumPy 2.3.5 bestanden 27 Tests einschließlich der Gegenprüfungen für GG2 und GK in 7,030 s ohne Warnungen, Auslassungen oder Abbrüche. Der abschließende GM-Nachbau dauerte 13,492 s und blieb bytegleich. Die unabhängige Nachrechnung bestätigte alle 73.728 Dreier- und ebenso viele Einzelentscheidungen normal und mit `-O`.

## Nachprüfung auf 256 neuen Starts

[Vorabplan](PT11GM_REPEAT_PLAN.md) · [Labor](evidence/pt11/social11gf/repeat_gm.py) · [Daten](evidence/pt11/social11gf/repeat11gm.json) · [Unabhängige Nachrechnung](evidence/pt11/social11gf/verify_repeat_gm.py)

**Bei einer abweichenden Regel je Spender bestätigt sich der Vorteil gegenüber einfachem Mitteln. Bei übereinstimmenden Regeln bleibt er offen.** Getestet mit den unveränderten Verfahren auf den Starts 22128–22383. Pro Zeile 6.144 Aufträge mit drei zugleich benötigten Entscheidungen. Der lokale Kopf hat denselben Eigenunterricht und erhält keinen Import. Der Vergleich mit einfachem Mitteln verwendet dieselben Lieferungen.

| Bedingungen | Lokal | Nur A | Nur B | Mittel | Vertauscht | Integriert | Differenz zum Mittel pro Start mit 95-Prozent-Intervall |
|---|---:|---:|---:|---:|---:|---:|---|
| Passend, sechs eigene Beispiele | 2.146 | 2.773 | 2.786 | 3.636 | 2.076 | 3.318 | −1,242 [−1,492 bis −1,000] |
| Passend, zwölf eigene Beispiele | 2.623 | 3.427 | 3.422 | 3.964 | 2.569 | 4.005 | +0,160 [−0,043 bis +0,359] |
| Abweichend, sechs eigene Beispiele | 2.146 | 2.514 | 2.535 | 2.018 | 2.090 | 2.883 | +3,379 [+3,055 bis +3,711] |
| Abweichend, zwölf eigene Beispiele | 2.623 | 3.129 | 3.124 | 2.243 | 2.581 | 3.550 | +5,105 [+4,781 bis +5,430] |

Gegenüber dem Mittel nach zwölf eigenen Beispielen gewinnt der Kopf 100 Starts und verliert 83 bei passender Tendenz, bei gestörter 248 und 5. Auf 6.144 Einzelproben erreicht er 5.343 bzw. 5.132 gegenüber 4.604 lokal. Die ursprüngliche Bedingung ist jeweils erneut erfüllt. Die zusätzliche Anforderung an die untere Intervallgrenze gelingt nur bei gestörten Lieferungen. Beim deskriptiven Bootstrap werden 9.999-mal vollständige Starts samt beider Vergleichspartner gezogen. Die vier Zahlen je Eintrag im Feld `intervals` sind Summe, untere und obere Grenze sowie Zahl der Starts als gemeinsamer Divisor. Die gepaarten Aufgaben innerhalb eines Starts gelten nicht als unabhängige Stichproben.

Die beiden Zustände, alle Vergleichsköpfe, der einzelne Anwendungskopf und 1.536 weitere Ergebnisse nach Entzug wurden erneut in isolierten Prozessen geprüft. Der erste Aufruf der gesonderten Nachrechnung las eine noch leere Ausgabedatei während der laufenden Messung und brach ab. Nach Abschluss stimmten Daten, unabhängige Rekonstruktion und erneute Ausführung überein. Das Verfahren setzt kompatible Merkmale, dieselbe Bedeutung der Koordinaten und bekannte Herkunft voraus. Die Kosten des Unterrichts der Geber bleiben real. Die Untersuchung zeigt keine Einsparung gegenüber einem gleich großen gemeinsamen Gesamttraining.
