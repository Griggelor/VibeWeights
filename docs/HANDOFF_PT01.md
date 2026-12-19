# VibeWeights · Übergabe nach PT01 am 19. Dezember 2026

**Fortsetzungspunkt ist dieser Dokumentationszweig auf Basis von [#904](https://github.com/Griggelor/VibeWeights/pull/904).** Die fünf Entwürfe bauen aufeinander auf. Der bisherige Ausgangspunkt ist die [Übergabe nach Lab 05](HANDOFF_2026-12-19_LAB05.md). Die Arbeiten liegen getrennt von main. Keine Freigabe und keine Übernahme eines trainierten Nachkommen in die Anwendung.

## Vier Fragen und Konsequenzen

1. **[Parametrisches Lernen in Phi](NATIVE_PT01_RESULTS.md)**. Ein geänderter Tensor, 16 Schritte und 82,5 % geringere Kreuzentropie auf dem Übungsmaterial. Bei der Entwicklung kippen die Antworten pro Familie auf jeweils eine einzige Klasse. Je 2/4 Anwendungen und 1/5 Kontrollen. Vier neue Treffer, sieben Verluste auf 16 unterschiedlichen Texten. Der [Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/50533512580) endet fachlich mit STOP_DEVELOPMENT. Kalibrierung und Abschluss bleiben für Modellmessungen ungenutzt.
2. **[Weltmodell](WORLD06_RESULTS.md)**. 12/20 streng richtig, nach Zusammenfassen identischer Fragen 9/15. Beobachtete Nulländerung und null Takte sind stabil. Bei fehlender Regel bleiben nur 2/8 strenge Treffer. Zwei richtige Enthaltungen verfehlen die Ausgabeform. Eine vertauschte Reihenfolge kippt beide Vorzeichenfälle in L.
3. **[Weltbezogener Zugriff](KNOWLEDGE06.md)**. Die [unveränderte Referenz](https://github.com/Griggelor/VibeWeights/actions/runs/50531980712) mit dem gezielt ausgewählten Eintrag löst alle acht Anwendungen und sämtliche Kontrollen. Bei Übergabe beider Regeln wechseln fünf der acht Antworten mit der Reihenfolge. Die exakte Zuordnung durch den Host ist weiter notwendig.
4. **[Korrektur, Widerruf und Erhalt anderer Antworten](PARAMETRIC_SPECIALISTS_RESULTS.md)**. Die getrennt trainierten kleinen Modelle übertragen in strukturell passenden Aufgaben auf neue Paare. Der Textversuch löst 16/16 neue Kombinationen in fünf Starts, scheitert aber bei Wechsel des Bezugs und Verlust eines Symbols. Im [gekoppelten Versuch](https://github.com/Griggelor/VibeWeights/actions/runs/50533665036) bleiben nach reinem Journalwiderruf 8/8 Antworten veraltet. Nach explizitem Zurücksetzen des Weltparameters erfolgen 8/8 Enthaltungen und 56/56 richtige Antworten in anderen Welten. Dies ist ein Eingriff in den kleinen Experten. Korrektur und Vergessen in Phi sind offen.

## Arbeitsweise und Überprüfung

Zwei parallele Arbeitspakete umfassten die Konstruktion des Weltversuchs mit festen Gegenproben und die Auswahl aktueller Journaleinträge mit Lebenszyklustests. Die Integration umfasst das vorab festgelegte Datenmanifest, getrennte Prozesse für Lernen und Auswertung, die beiden kleinen Modelle, die Verbindung zum Journal und den Abgleich der tatsächlichen Antworten. Verwendet wurden ausschließlich synthetische Beispiele. Die Kontrollfragen zu Allgemeinwissen und Arithmetik sind feste Anker. Keine Nutzerdialoge im Training.

| Entwurf | Stand | Thema | Ubuntu je Job | Windows je Job |
|---|---|---|---:|---|
| [#900](https://github.com/Griggelor/VibeWeights/pull/900) | [31f54fb8f2](https://github.com/Griggelor/VibeWeights/commit/31f54fb8f289c1781585aba67ed7600bfd884fa5) | Unverändertes Phi, Weltmodell und Journal | [1392](https://github.com/Griggelor/VibeWeights/actions/runs/50531980609) | 1391 bestanden, 1 Fehler |
| [#901](https://github.com/Griggelor/VibeWeights/pull/901) | [e54c5e0795](https://github.com/Griggelor/VibeWeights/commit/e54c5e0795e0fa4b963053953d6466481f1e2ff7) | Bilinearer Experte | [1396](https://github.com/Griggelor/VibeWeights/actions/runs/50532230553) | 1395 bestanden, 1 Fehler |
| [#902](https://github.com/Griggelor/VibeWeights/pull/902) | [73340a0eec](https://github.com/Griggelor/VibeWeights/commit/73340a0eecc2c6676c3d74c9ae4140e1ccd551e4) | Text und Gegenproben | [1398](https://github.com/Griggelor/VibeWeights/actions/runs/50532459709) | 1397 bestanden, 1 Fehler |
| [#903](https://github.com/Griggelor/VibeWeights/pull/903) | [105a509f0e](https://github.com/Griggelor/VibeWeights/commit/105a509f0ee2d83edee315606e12d512c3128d7d) | Isoliertes Training von Phi, LF-Korrektur | [1400](https://github.com/Griggelor/VibeWeights/actions/runs/50533512481) | 1400 bestanden |
| [#904](https://github.com/Griggelor/VibeWeights/pull/904) | [3888ccc89b](https://github.com/Griggelor/VibeWeights/commit/3888ccc89b105a4f448dfeb5f6bba6a77e5ed7bf) | Journal und lernender Textexperte | [1401](https://github.com/Griggelor/VibeWeights/actions/runs/50533664870) | 1401 bestanden |

Die Links der Ubuntu-Spalte öffnen jeweils die gesamte CPU-Matrix. Beide Plattformen laufen mit Python 3.12 und 3.13, je zwei Warnungen. In den ersten drei Ständen führt die Windows-Zeilenumwandlung zu einem anderen Hash der Fragen. Ab #903 schreibt der Generator die festgelegten Bytes und prüft alle 16 Dateien. Die frühesten sechs Windows-Fehler bleiben in den verlinkten Läufen sichtbar. Die beiden jüngsten Stände bestehen jeweils alle vier Umgebungen. Die zusätzlichen Offline-Prüfungen auf diesem Dokumentationszweig sind separat ausgeführt.

## Reproduktion

Im Repository mit Python 3.12 und installiertem Paket oder src im Suchpfad ausführen.

```sh
PYTHONPATH=src python scripts/check_round06.py
```

Der [Prüfer](../scripts/check_round06.py) vergleicht den vollständigen Dateibestand mit dem [Manifest](evidence/round06/manifest.json), erzeugt die fixierten synthetischen Eingaben in einem temporären Verzeichnis und berechnet die Treffer und die Abbruchentscheidung aus den gespeicherten Berichten neu. Er prüft die Hashes der nativen Wiederholungen und die Identität der Fragen. Er führt keine neue Phi-Inferenz aus. Bei den kleinen Modellen werden Vorhersagen neu erzeugt und der Kapazitätsvergleich und das Texttraining wiederholt. Einzeldiagnosen über die Argumente parent, native, world, specialists und joined lassen den Gesamtdateiabgleich aus.

Die verlinkten Actions-Läufe enthalten die technische Ausführung. Das Archiv bewahrt die JSON-Dateien aus den Ergebnisartefakten sowie lokale Messungen der kleinen Modelle auf. Die ZIP-Prüfsummen und der Inhalt der archivierten JSON-Dateien wurden beim Einlesen mit GitHub abgeglichen. Die Lernparameter der kleinen Experten sind enthalten. Die unveränderten großen Modellgewichte liegen außerhalb des Repositories. Eine exakte Wiederholung auf denselben Aufgaben belegt Reproduzierbarkeit. Für weitergehende Aussagen sind neue, unabhängige Aufgaben nötig.

## Nächster sinnvoller Versuch

Zuerst den bestehenden Nachkommen ausschließlich an den acht Übungsfragen und den bereits verwendeten Entwicklungsfragen untersuchen. Ohne weiteren Fit die freie Ausgabe, die Rangfolge der beiden Klassen und die Wahrscheinlichkeit für Unknown vor und nach dem Eingriff vergleichen. Für die mehrteiligen Zielwörter getrennt die vollständige Sequenz und den ersten Token erfassen. Das Delta liegt laut GitHub bis zum 19. März 2027 im [Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/50533512580). Keine Optimiererserie und keine Nutzung der zurückgehaltenen Stufen für diese Diagnose.

Für neue Aufgaben weiterhin den aktuellen, explizit bestätigten Journaleintrag als Vergleich verwenden. Den kleinen Experten mit neuen Regelfamilien, Ausnahmen und eindeutigen Gegenbeispielen für Widerruf und Referenzwechsel prüfen. Im Weltmodell dieselbe Frage mit vertauschten Raumnamen, Startwerten und Reihenfolgen untersuchen. Die hier ausgewerteten Fälle bleiben Entwicklungsmaterial.
