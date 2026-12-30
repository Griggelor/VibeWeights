# PT11HT bis HX · Wann hilft eine andere Lernstrategie?

[Ausgang](https://github.com/Griggelor/VibeWeights/commit/038710cbf0969deeba2b902f1a286f5a4bc9be00) · [Pläne HT bis HW](https://github.com/Griggelor/VibeWeights/commit/1e6c32ae0df12ec3d0f81624019ac6d603a5f926) · [Folgeplan HX](https://github.com/Griggelor/VibeWeights/commit/8508db3c3657997c4065a088818f9a1b746629ff) · [Getesteter Code](https://github.com/Griggelor/VibeWeights/commit/8aac789057e4981bdddc9bc095abc88d1b149f39) · [Prüflauf](https://github.com/Griggelor/VibeWeights/actions/runs/52701644901) · [Weiterarbeiten](BACKLOG.md#nächste-arbeitspakete)

**Empfehlung.** Die einfache Korrektur von GP2 für stabile Aufgaben, die bisherigen HL-Wege für Regelwechsel und die flexible GS-Wahl im Sprachversuch als Vergleich erhalten. Der neue Lerner gewinnt deutlich bei exakter Umkehr. Das ist eine eigene Fähigkeit. Bei unabhängig wechselnden Regeln fehlt der Vorteil. Die vollständige Rechnung aller neun Erklärungen ist teuer. Im nächsten Versuch sollte der Empfänger entscheiden, wann sich diese Rechnung lohnt.

## Befunde und Entscheidungen

| Stufe | Eigene Messung | Konsequenz |
|---|---|---|
| [HT](PT11HT_RESULTS.md) | Aus dem Erfolg einer ausgeführten Handlung neun vorab festgehaltene Prognosen bewerten. Drei von sechs Lagen erfüllen das Kriterium. Bei schleichendem Wandel nur 7 und 9 Anzeigen unter 192 betroffenen Tätigkeiten. | Wenige Fehlalarme können durch geringe Empfindlichkeit entstehen. Die Gewichte können sich auch ohne Alarm anpassen. |
| [HU](PT11HU_RESULTS.md) | Die verbleibenden Anteile einer Zwischenstufe neu berechnen. Gegen pauschales Verwerfen in allen vier Vergleichen mehr Aufträge. Alle 2.304 Entzüge stimmen mit getrenntem Neuaufbau überein. | Bei verfügbarer direkter Herkunft alle sechs Einzelbeiträge als starke Kontrolle behalten. Nur mit dem Verwaltungsstand ist gezielter Entzug möglich. |
| [HV](PT11HV_RESULTS.md) | Kauf, eigene Frage, spätere Frage und Verzicht je Tätigkeit erproben. Trotz weniger schädlicher Übernahmen 99 und 88 richtige Teilantworten hinter flexibler Wahl bei gleichen Gesamtausgaben. | Die neue Bewertung bleibt Versuch. Verdrängte Gelegenheiten und seltene richtige Antworten getrennt beobachten. |
| [HW](PT11HW_RESULTS.md) | Nach acht Prozessabbrüchen stimmen alle 96 Entscheidungen mit dem durchgehenden FT-Unterricht überein. Davon 40 echte Folgeentscheidungen nach der bestätigten Unterbrechung. | Lokale Fortsetzung für den flexiblen HB-Weg belegt. Offene Arbeit kann erneut ausgeführt werden. |
| [HX](PT11HX_RESULTS.md) | Aus HT-Lernspuren die Zuverlässigkeit beim nächsten Kontakt schätzen. Unter Umkehr 890 und 1.326 Aufträge gegenüber 784 und 1.177 der stärksten Kontrollen. Unter abrupten neuen Regeln 648 und 769 gegenüber 673 und 821. | Umkehr und freien Richtungswechsel künftig getrennt prüfen. Kein allgemeiner Vorrang für die Vorhersage. |

Der Projektinitiator hat Selbstlernen, selektive Gewichtsübernahme, Kernschutz und die Fortsetzung mit Agenten vorgegeben. ChatGPT und drei Agenten haben Vergleichswege, Daten, Preisregeln, Schutzprüfungen und Erfolgskriterien entworfen. Die Empfänger ermitteln aus Beobachtungen Gewichte, Quellenunterstützung, Übernahmen und Unterricht. Darstellungen, Verlaufsmerkmale, Preisrahmen und zulässige Wege sind hier vorgegeben. Die Versuche entwickeln keine neuen Eingangsmerkmale aus freier Sprache. Der Weltbildkern und die aktive Population blieben unverändert. Cale bleibt optional. Keine neue Strix-Halo-Messung.

## Nachbau

Vollständiger Checkout des Forschungszweigs. Lokal mit Python 3.12.16 und NumPy 2.3.5. Die unabhängigen Nachrechnungen verwenden die Standardbibliothek und frühere Prüfer aus demselben Repository. Die Prüfungen ändern keine Belege. Für den Nachbau aller Daten startet das Skript höchstens drei Laborläufe gleichzeitig. Einzelne Wege sind beispielsweise mit den Argumenten ht hx wählbar.

```bash
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=docs/evidence/pt11/choice11ht
python -B -I -S -W error "$d/verify.py"
python -B -I -S -O -W error "$d/verify.py"
python -B -I -S "$d/compare.py"
PYTHONHASHSEED=728 python -B -W error "$d/reproduce.py"
PYTHONHASHSEED=71 python -B -W error -m unittest $(cat "$d/regression.txt")
python -B -O -W error -m unittest test_choice11ht test_lineage11hu test_lesson11hv test_resume11hw test_anticipate11hx
python -B -W error "$d/cost.py"
```

[Prüfsummen](evidence/pt11/choice11ht/index.json) · [Nachrechnung](evidence/pt11/choice11ht/verify.py) · [Vergleiche](evidence/pt11/choice11ht/compare.py) · [Nachbau](evidence/pt11/choice11ht/reproduce.py) · [Modulliste](evidence/pt11/choice11ht/regression.txt) · [Workflow und vollständige Abhängigkeiten](../.github/workflows/pt11bc-check.yml)

Die Auswertung liefert pro Verfahren die Zahl vollständiger Dreier, aller Einzelantworten, seltener Einzelantworten und der Einzelantworten unveränderter Tätigkeiten, danach Startsiege und Niederlagen des jeweils letzten Weges gegenüber dieser Kontrolle. Der vollständige Nachbau prüft die tatsächliche Programmausführung. Die getrennten Nachrechnungen prüfen Ergebnisse und Entscheidungen ohne Import der Lernprogramme. HV geht dabei von gespeicherten Gebotsmerkmalen aus. Die Absicherung der Merkmalsherkunft und die Prozessabbrüche erfordern den Nachbau.

## Prüfung und Fehlerbehandlung

| Prüfung | Beobachtung |
|---|---|
| Vorherige Runde | Archiv GZ bis HS mit sechs Nachrechnungen bestätigt. Die erste lokale Testauswahl scheiterte an fehlenden Modulen und historischen Daten der Teilkopie. Nach Ergänzung 314 bestehende Tests in 52,398 s bestanden. |
| Integriert lokal | 351 Tests aus 67 Modulen in 54,765 s bestanden. Alle 37 neuen Tests zusätzlich optimiert in 9,386 s bestanden. |
| GitHub | 2.647 PT11-Tests in 165,764 s, sieben Studio-Tests in 7,103 s und drei Browsertests in 4,098 s bestanden. Frühere Lernwege und feste Artefakte erneut geprüft. Die lokalen Tests überschneiden sich mit GitHub. |
| Belege | Alle fünf Dateien in 128,309 s bytegleich nachgebaut. Unabhängige Nachrechnungen regulär in 57,204 s und optimiert in 59,861 s abgeschlossen. |
| Gegenproben | 13 Eingriffe in einer temporären Kopie erkannt. Jede Messdatei und die Modulliste einzeln verändert und entfernt sowie eine zusätzliche Datei eingefügt. Fachliche Gegenproben in den Einzelberichten. |

Keine Auslassungen in den erfolgreichen Tests ausgewiesen. Beim Studio-Download meldet Node den veralteten Aufruf Buffer(). Die erste lokale HTTP-Bereitschaftsprobe auf dem GitHub-Runner traf den Server vor dem Start. Die vorgesehene Wiederholung gelang. Die späteren Commits betreffen Nachweise und Dokumentation. Keine Veröffentlichung der Laborgewichte in der aktiven Population.
