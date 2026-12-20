# PT06N · Wie die Sprachpopulation lernt

20. Dezember 2026 · [Vorabplan](PT06N_PLAN.md) · [Anleitung zum Dialog](PT06N_INQUIRY.md) · [Ausgangspunkt PT06M](PT06M_MECHANISMS.md) · [Nächste Schritte](ACTIVE_ROADMAP.md)

**Drei Mechanismen lösen drei verschiedene Aufgaben.** Der Dialog erfragt weitere Belege für eine neue Formulierung. Die sozialen Köpfe lernen bei geteiltem Wissen, wer eine Frage bearbeitet und wen er dazu einlädt. Ein gesonderter Versuch erzeugt und prüft nach zwei Fehlschlägen neue Lesarten. Die letzte Variante spart in diesem Versuch keine Arbeit gegenüber direktem Unterricht mit zugänglichen Fakten. Das lokale Gespräch startet weder eine Population noch eine Geburt.

## Lernen im Gespräch

Ein Beispiel aus dem [zweiten Bestand](evidence/pt06n/challenge06n.json) lautet „Welche Aufschrift ist dem Paket Ravikacavo in Ravikabeli zugeordnet?“ Eine zweite Frage benutzt „Wie lautet das Kennzeichen, das Paket … trägt?“. Die Antwort auf die erste Frage passt absichtlich zu zwei Fakten. Die zweite Beobachtung erlaubt eine Vermutung. Der [Dialog](../src/vibeweights/inquiry06n.py) verlangt nun je einen neuen Beleg für genau die erste und die zweite Formulierung. Beide müssen aus bestätigten Fakten eindeutig deutbar sein. Bei Fragen gibt die Lehrperson die bekannte Antwort mit. Bei Aussagen muss die Zuordnung einschließlich Wert stimmen. Ein gemeinsames Ja übernimmt die beiden Formen. Die bisherigen einfachen Paare bleiben mit zwei Beobachtungen lehrbar.

| Frische Serie nach Laden | Aussagen | Fragen | Nur die ersten zwei Beobachtungen mit PT06V | Zwei manuell getrennte Lektionen mit je zwei Beispielen |
|---|---:|---:|---:|---:|
| [Eindeutige Ausgangsfakten](evidence/pt06n/inquiry_scores.json) | 8/8 | 8/8 | 0/16 | 16/16 |
| [Erster Beleg mehrdeutig](evidence/pt06n/challenge_scores.json) | 8/8 | 8/8 | 0/16 | 16/16 |
| Dieselbe zweite Serie, Mehrdeutigkeit am zweiten Beleg | 8/8 | 8/8 | 0/16 | 16/16 |

Die beiden unabhängigen Serien umfassen insgesamt **32 verschiedene Prüfäußerungen**. Die dritte Tabellenzeile wiederholt 16 davon. Jede Serie umfasst alle acht Basisrelationen. In der zweiten haben sie die jeweils andere Sprachhandlung. Testnamen sind vom Unterricht getrennt. Geprüft werden die tatsächliche Antwort oder der vollständige Faktenstand nach Bestätigung. Kein falscher aktivierter Sinn. Jede der acht Kontrollbedingungen in der ersten und zwölf in der zweiten Messung bestand pro Anordnung in allen acht Familien. Dazu gehören Abbruch, Neustart, widersprüchliche Stütze, kein vorzeitiges Speichern sowie der gezielte Widerruf einer Form bei Erhalt der anderen. Der Zugewinn ist, dass das Programm die zwei fehlenden Beispiele selbst anfordert und gemeinsam zur Bestätigung vorlegt. Es lernt hier weder ohne Beispiele noch aus einer freien Unterhaltung.

### Wie der Fehler auffiel

Die [erste Serie](evidence/pt06n/inquiry06n.json) bestand sofort. Bei einer vereinfachten Wiederholung der älteren PT06V-Daten gelangen ebenfalls 96/96. Die alte Prüfung enthielt aber einen zusätzlichen konkurrierenden Fakt. Mit diesem Fakt erreichte auch die neue Rückfrage zunächst nur **86/96**. Sie verlangte für beide Ausgangsfälle sofort Eindeutigkeit. [Messung vor der Änderung](evidence/pt06n/replay_before.json) und [Plan zur Korrektur](PT06N_CONTRAST.md).

Jetzt darf sich eine Unsicherheit ausschließlich auf die Beziehung eines der beiden Ausgangsbeispiele beziehen. Konkurrierende Rollen sind gesperrt. Die zweite Beobachtung muss eine eindeutige Beziehung vorgeben. Die erste muss zu dieser passen oder umgekehrt. Erst zwei weitere eindeutige Belege erlauben die Vorschau. Auf den alten Sätzen ergeben sich [96/96](evidence/pt06n/replay_after.json) statt 86/96 mit dem heutigen PT06V. Zehn zusätzliche Beobachtungen waren in fünf von 48 Familien nötig. Die [Wiederholung](../scripts/replay_inquiry06n.py) stellt beiden Verfahren dieselben zwei zusätzlichen Stützfakten bereit, erzeugt die neuen Beispiele durch Austausch der Namen und vergleicht mit und ohne konkurrierenden Fakt. Die alten Ergebnisse aus der [ursprünglichen Entwicklung](PT06V_RESULTS.md) bleiben erhalten. Den neuen Dialog und die Wertung haben wir [vor der Auswertung der zweiten Serie festgeschrieben](https://github.com/Griggelor/VibeWeights/commit/403bac0d3b20bcb28567b2c061968f017d20f253).

## Wie vier Experten ihre Partner finden

Der [Sensor](../src/vibeweights/perception06n.py) vergleicht acht ungeordnete Übungsfragen ohne Besitzer, Antworten oder Bedeutungen. Zwei unterschiedliche Namenspositionen bei ansonsten gleichem Wortlaut ergeben ein Muster. Vier Muster erhalten je eine eigene Koordinate. Eine fünfte, untrainierte Koordinate ist für unbekannte oder mehrdeutige Fragen reserviert. Wortfolge und Satzzeichen bleiben erhalten. Das ist eine starke Vorgabe für die Form der Eingaben.

Zwei [Sprachprofile](../src/vibeweights/peer06m.py) lernen vorher je zwei Formen an bekannten Tatsachen. Zwei andere Profile besitzen die jeweiligen Übungs- und Prüffakten, einschließlich der Werte für die späteren Fragen. Die neuen Fragen selbst bleiben bis zur Auswertung zurück. Ziel ist das Zusammenspiel bei geteiltem Wissen. Die Übersetzung in die gemeinsame Grundform ist vorgegeben. Die Namen und Werte stammen aus den jeweiligen Fragen und gelernten Fakten.

| Frage aus den [vier Kursen](evidence/pt06n/courses06n.json) | Erstes gelerntes Team | Antwort |
|---|---|---|
| Was ist das Zeichen von Paket Elmar in Elina, während die Farbe bekannt ist? | reader-0 und table-0 | Kreuz |
| Was ist die Farbe von Paket Elmar in Elina, während das Zeichen bekannt ist? | reader-1 und table-1 | Weiß |

Die [soziale Laufzeit](../src/vibeweights/social_learning.py) erkundet mögliche Zweiergruppen. Ein externer Prüfer erkennt eine einzige richtige Sachantwort neben Rückfrage oder Enthaltung. Er teilt den Köpfen keine Zuständigkeiten mit. Die [Übung](../src/vibeweights/network06n.py) wiederholt den ersten erfolgreichen Versuch mit identischer Besetzung in einer lernenden und einer eingefrorenen Sitzung. Pro Thema kann der Leser zunächst eine Frage selbst lösen. Zwei weitere erfordern Kooperation. Beide Profile bleiben unverändert.

Beim ersten Beispiel steigt die Eigenaktivierung des Lesers über 0,15 und 0,2775 auf 0,385875. Die Schwelle beträgt 0,35. Das Faktenprofil bleibt bei 0,2775. Es kommt über eine gerichtete Einladung mit 0,36 bei einer Schwelle von 0,2 hinzu. Nach Wiederöffnung des SQLite-Journals gibt es keine erzwungene Ziehung und keine Lernschritte. Der Empfangskopf akzeptiert hier schon im Ausgangszustand. Sein eigener Zusatznutzen bei schädlichen Nachrichten wird in [PT06M](PT06M_SOCIAL.md) getrennt geprüft.

| Vergleich je Anordnung und Startwert | Ergebnis |
|---|---:|
| Gelernte Teams | 16/16, je Thema 4/4 |
| Nachträglich bestes festes Team | 4/16 |
| Nachträglich bestes Team je ungeordneter Wortmenge | 8/16 |
| Alle sechs Paare gleich häufig erzwungen | 16/96 Paarversuche |
| Ohne Lernen, Einladung oder Austausch, jeweils einzeln | jeweils 0/16 Sachantworten |
| Falscher Impuls, einer der beiden Teilnehmer entzogen, Verneinung oder unbekannte Form | jeweils 0/16 Sachantworten |

[Einzelmessungen](evidence/pt06n/teams_scores.json) für die Startwerte 0, 37, 91 und zwei Verteilungen der Fakten. Bei vertauschter Zuständigkeit wählten die **neu trainierten** Köpfe für jede der 16 Fragen den anderen Faktenpartner. Das sind sechs Läufe mit denselben 16 Fragen. Eine laufende Umstellung im bestehenden Journal bleibt offen. Der Aufwand für die Erkundung betrug 192 oder 240 Textaufrufe, für das Lernen 72, für die parallele eingefrorene Kontrolle weitere 72 je Lauf. Ein vollständiger Zweierdurchlauf benötigt sechs Aufrufe einschließlich der Gegenproben. Die Budgetvergleiche gelten für die Beantwortung. Sie verrechnen keine Trainingskosten.

## Was die Mutation tatsächlich verändert

Im [getrennten Versuch](../scripts/trial_birth06n.py) kennen die Eltern bereits eine andere Form. Zwei protokollierte Fehlschläge liefern ein neues Satzmuster. Ein unabhängiger [Nachkomme](../src/vibeweights/birth06n.py) erhält eine Kopie des Profils und einen neuen, zunächst neutralen Ausgabekopf. Nur seine 16 Zahlen werden durch den [vorhandenen Gaußoperator](../src/vibeweights/full_expert_mutation.py) verändert. Bei Startwert null gilt die Ersatzskala 1 mit Rate 0,05. Das Maximum entscheidet über acht bekannte Beziehungen in zwei Rollenfolgen. Die 128 festgelegten Seeds deckten alle 16 Möglichkeiten ab. Gleiche Entscheidungen werden vor der Prüfung zusammengefasst. Eine unvollständige Abdeckung verhindert die Aufnahme.

Zwei Lesarten liefern im ersten Fall den richtigen Wert. Im zweiten bleibt genau eine übrig. Diese muss zwei weitere Beispiele bestehen. Erst dann nimmt der Versuch das neue Material über eine explizite experimentelle Erweiterung auf. Die ursprünglichen Profile und Kopfstände bleiben erhalten. Es folgen drei gemeinsame Übungen, die Rekonstruktion aus eigenem Material und Journal sowie vier neue Fragen pro Thema.

| Beziehung | Kanal und Seed | Richtige Antworten | Nullkopie | Direkter Unterricht mit eigenen Fakten | Kanal und Seed bei vertauschten Rollen |
|---|---|---:|---:|---:|---|
| Zeichen | 1 / 12 | 4/4 | 0/4 | 4/4 | 0 / 21 |
| Farbe | 3 / 4 | 4/4 | 0/4 | 4/4 | 2 / 2 |
| Futter | 9 / 69 | 4/4 | 0/4 | 4/4 | 8 / 18 |
| Spielzeug | 11 / 0 | 4/4 | 0/4 | 4/4 | 10 / 3 |

[Erste Messung](evidence/pt06n/birth_scores.json). Bei zwei passenden Lesarten in beiden Ausgangsfällen wurde in allen vier Familien die Aufnahme blockiert. Ohne Kind, ohne Faktenpartner oder ohne Austausch blieb jede neue Sachantwort aus. Eine alte Fähigkeit des Kindes wurde an einer früheren Frage geprüft. Das gesamte unabhängige Material umfasst je 4.762 bis 4.764 Bytes. Pro Familie kosten die 17 Vertreter einschließlich Nullkopie für je zwei Fälle 204 Textaufrufe und die Bestätigung weitere zwölf. Fehlschläge, anschließende Übung und Kontrollen kommen hinzu.

Alle Gewinner setzten zuerst den Schlüssel und dann die Welt ein. Deshalb folgt eine [nachträgliche Gegenprobe](../scripts/trial_stress06n.py) mit denselben Texten und Antworten und ausschließlich vertauschten Adressen im Faktenbestand. Die anderen vier Kanäle in der letzten Spalte gewannen und lösten erneut alle 16 Fälle. Ein falscher zweiter Bestätigungswert verhinderte in allen vier Fällen die Aufnahme. [Messprotokoll](evidence/pt06n/stress_scores.json).

**Entscheidung für den Prototyp.** Direkt erreichbare Fakten zuerst über den Bestätigungsdialog nutzen. Kooperation hat einen belegten Zweck bei getrennten Fähigkeiten. Die Mutation demonstriert eine begrenzte Suche über vorgegebene Sprachhandlungen. Eine vollständige Aufzählung wäre hier ebenfalls möglich. Ein Vorteil gegenüber direktem Unterricht, eine Änderung von Phi oder ein selbstständig wachsendes allgemeines Sprachmodell sind nicht belegt.

## Reproduktion und Fehlerhistorie

Aus einem vollständigen Checkout mit den CPU-Abhängigkeiten des [Workflows](../.github/workflows/pt06n.yml) ausführen. Die drei Sprachversuche benötigen bei Ausführung als Skript nur die Standardbibliothek. Die sozialen Versuche laufen mit synthetischen Profilen in temporären Journalen. Dort werden auch Texte gespeichert. Keine fremden Profile verwenden. Die soziale Laufzeit gibt keine Antworten automatisch frei.

```sh
python -m pytest -q tests/test_inquiry06n.py tests/test_perception06n.py tests/test_network06n.py
python scripts/trial_inquiry06n.py
python scripts/trial_contrast06n.py
python scripts/replay_inquiry06n.py
python scripts/trial_teams06n.py
python scripts/trial_birth06n.py
python scripts/trial_stress06n.py
```

Der [erste Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/50655373608) scheiterte beim Import von safetensors.torch wegen fehlendem packaging. Der Unterrichtstest hatte bestanden. Vor der ersten sozialen Wertung wurden die Abhängigkeit ergänzt und nach Gegenprüfung inaktive Köpfe vor der Übung, identische Paarbesetzung, gleiche Aufrufzahl und ausbleibende Sachantworten bei Entzug explizit geprüft. Der [erste vollständige Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/50655516629) lieferte die drei Ausgangsprotokolle. Der [zweite Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/50656154370) reproduzierte alle drei bytegleich, bestand zehn Tests und ergänzte die Rollengegenprobe. Der abschließende PR-Workflow vergleicht alle sechs aktuellen Messdateien mit dem archivierten Stand. Endgültige Plattformbefunde im GitHub-Entwurf.

Als Nächstes sollen wechselnde Zuständigkeiten im selben Journal und die Kosten einer gezielten Korrektur untersucht werden. Unbekannte Wortfolgen, widersprüchliche Auskünfte, Langzeitstabilität und die Freigabe für echte Nutzer bleiben offen.
