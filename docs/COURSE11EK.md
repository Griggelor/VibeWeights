# PT11EK bis EO · Nachbau und Messgrenzen

[Ergebnisse der Rückfragen](PT11EK_RESULTS.md) · [Verbund](PT11EL_RESULTS.md) · [Orte und Quellen](PT11EM_RESULTS.md) · [Lehrrevisionen](PT11EN_RESULTS.md) · [Expertenaufbau](PT11EO_RESULTS.md) · [Messindex](evidence/pt11/inquiry11ek/index.json)

## Offline prüfen

Im Stammverzeichnis des Forschungszweigs. Der erste Befehl überprüft sieben Messberichte und eine Zeitdatei gegen den Index. Er rechnet Budget, Fehlerkosten, Kontrollen, Folgeaufgaben und zentrale Aussagen nach. Er führt keine Modelle aus. Der zweite Befehl baut den lokalen Empfänger in einem temporären Verzeichnis neu auf und führt die Versuche aus. Linux x86-64, Python 3.12, NumPy 2.3.5. Weitere Einstellungen für BLAS und wechselnde Hashstarts setzt das Skript.

```sh
python -B docs/evidence/pt11/inquiry11ek/verify.py
python -B docs/evidence/pt11/inquiry11ek/reproduce.py
```

Der zweite Lauf benötigt weder Spendergewichte noch Netzwerk. Er reproduziert die 576 lokalen Vergleiche aus EK und EK2, die fünf vollständigen lokalen Berichte und kontrolliert 15 unveränderte Eingabedateien des Empfängers. Jede Phase läuft mit eigener Python-Instanz. Die wiederholten Auswertungen haben einen anderen Hashstart. Der lokale Nachbau vergleicht alle Felder der lokalen Arme mit dem archivierten R2-Lauf. Er prüft die ursprüngliche Herkunft der R2-Vektoren nicht erneut.

## Forschungspfad

1. [Daten aufteilen](../scripts/lesson11ek.py). Die sechs Autorendateien liegen unter `scripts/ek_*.json` und `scripts/next_*.json`. Drei Ansichten trennen sortierte Angebote mit Startwissen, erlaubte Lehrerantworten und Prüfgruppe. Der Lehrer sieht die ausgewählte Frage, der Lernende nur die zugehörige Antwort.
2. [Optionale Auslese](../scripts/slim11eg3.py). Nur die Wörter der Angebote und Startsätze gelangen zu den R2-Eingangsvektoren. [Auswahl und Auswertung](../scripts/ask11ek.py) berechnet Prioritäten und die vertauschte Kontrolle. Nach Entfernen des Spenders startet die Unterrichtsphase. Der Prüflauf erhält gespeicherte Modelle, Abrechnungen, die Prüfgruppe und den eigenen Rollenleser. Das Skript kontrolliert die Trennung im jeweiligen Arbeitsverzeichnis. Die Quelldateien im Repository sind keine Sicherheitsgrenze.
3. [Inquiry](../src/vibeweights/inquiry11ek.py) besitzt die offene Frage. Nur die zu dieser Sitzung gehörige Frage ist beantwortbar. Der Aufrufer legt das Antwortbudget fest. Der Router in [School](../src/vibeweights/world11eh.py) entscheidet über die Welt. Die bisherige EH-Darstellung bleibt bytegleich. Das optionale Format `vw-ek-1` speichert zusätzlich gesperrte Wortmengen als Prüfwerte und kann bei vollständig widersprüchlicher Evidenz ohne positives Gewicht fortbestehen. Die alte binäre EH3-Achse akzeptiert nur die bisherige Darstellung.
4. [Council](../src/vibeweights/experts11el.py) ordnet der Welt einen aktiven Kopf zu. Der fachliche Rollenleser erzeugt das Ergebnis. [Workshop](../src/vibeweights/demand11eo.py) ist die optionale Aufbauvariante für zunächst leere Matrizen. Die ersten Pakete enthalten noch keine automatisch gebildeten Welten. EM erweitert nur den eingeschalteten Ortsleser. EN verwendet den ED3-Unterricht und eine eigene lokale Datenbank. Beide sind unabhängig vom EK-Budget.
5. Die Forschungsprogramme haben keine automatische Veröffentlichung oder Änderung an Studio, Standardpopulation und Weltbildkern. Die Messungen kontrollieren die untersuchten Eingaben und Skripte. Sie belegen keine allgemeine Sicherheit zukünftiger Schreibpfade.

## R2 vollständig wiederholen

Der [Actions-Workflow](../.github/workflows/pt11ek-ask.yml) legt die vollständige Reihenfolge für eine entbehrliche Arbeitskopie fest. Der originale [Auftrag mit Log](https://github.com/Griggelor/VibeWeights/actions/runs/52166216328/job/161310413353) verwendete den [Quellstand 634ac4db](https://github.com/Griggelor/VibeWeights/commit/634ac4dbf7aa28b7f342cfe798cbb7e348c2a393). Eine Wiederholung benötigt Netzwerkzugriff und Platz für etwa 2,59 GB Quelldateien sowie Arbeitsdateien. Der Auftrag liest die festgeschriebene Revision und prüft beide Quelldateien. Er verschiebt Unterrichtsdateien und entfernt das neu erzeugte Spenderverzeichnis. Im eigenen Arbeitsbaum die Offline-Prüfung verwenden.

Das Archiv enthält die beiden JSON-Ausgaben des echten Jobs unverändert als `ek.json` und `next.json`. Die Zeitdatei enthält die separat protokollierten Zeiten. Jeder Eintrag zählt 16 Starts, die Reihenfolge ist A und B. Die Messdaten des ursprünglichen EK-Fehlers sind unter `budgets.bits.active` in A erneut ausgeführt und erhalten. Die späteren Versuche zur Kopfentwicklung beziehen sich auf den lokalen Arm `confirmed` und den [Quellstand bbdde425](https://github.com/Griggelor/VibeWeights/commit/bbdde425865cbf87d22c8f8ddfbc6c6d0af7e0de).

## Regression

Die [vollständige PT11-Prüfung](../.github/workflows/pt11bc-check.yml) enthält weitere Bild-, Audio- und Studiovoraussetzungen. Der lokale Teilstand dieser Runde umfasste 771 Tests. Eine vollständige Arbeitskopie enthält weitere PT11-Tests. Die beiden Zahlen dürfen nicht addiert werden.

```sh
export PYTHONPATH=src:scripts PYTHONUTF8=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python -W error -m unittest discover -s tests -p 'test_*11e[k-o].py'
python -m unittest discover -s tests -p 'test_*11*.py'
```

[Letztes Testprotokoll](DEVELOPMENT_LOG.md#pt11ek-bis-eo--27-dezember-2026) · [Nächste Schritte](BACKLOG.md#nächste-arbeitspakete)
