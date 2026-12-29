# PT11GI · Zuständigkeit nach einem Abbruch

[Vorabplan](PT11GI_PLAN.md) · [Journal](../src/vibeweights/journal11gi.py) · [Versuch](../scripts/journal11gi.py) · [Daten](evidence/pt11/social11gf/journal11gi.json) · [Nachrechnung](evidence/pt11/social11gf/verify_gi.py)

**Beide unterbrochenen Schreibvorgänge ließen die bestätigte Revision sechs vollständig erhalten.** Erst die erneut ausgeführte, bestätigte Entziehung sperrte die erste Antwort in Revision sieben. Die andere blieb gültig. Nach Rückkehr zur ersten Zuständigkeit war ein neuer Beleg nötig. Keine unbestätigten Freigaben bei 40 Prüfungen.

## Wer entscheidet?

Der Projektinitiator verlangt rücknehmbare Zuständigkeiten bei unverändertem Weltbildkern. ChatGPT hat den Ereignisablauf und die Bindungsregeln entworfen. FG liefert die Bedeutung eines Belegs und die Auskunft des zugrunde liegenden Rats. Die beiden Schätzungen zur Zuverlässigkeit entstehen aus den ersten 32 bzw. allen 929 geschlossenen [GF-Lernfällen](PT11GF_RESULTS.md) und ihren sichtbaren Erststimmen. Die erste Stichprobe enthält nur einen ungültigen Fall. Ein negatives Ersturteil allein reicht dort noch für eine Freigabe. Mit dem vollständigen Lernstand führt dasselbe Urteil zur Enthaltung.

Das neue Journal bestätigt die zeitliche Folge über mehrere Fälle. Der Eingang eines Belegs ist an die Ausgangsdaten, den Fallplatz, die aktuelle Zuständigkeit, deren Generation, die bisherige FG-Geschichte und den geltenden Lernstand gebunden. Ein fremder Fall darf während der Wartezeit fortschreiten. Seine Änderung entwertet die wartende Nachricht nicht. Für die tatsächliche Veröffentlichung ist zusätzlich der aktuelle gemeinsame Stand erforderlich. Alle gegenwärtigen Antworten werden über `Journal.ask` neu gelesen.

## Zwei echte FG-Räte mit je zwei Fällen

Die Starts 1100 und 1101 ergeben je dieselbe Folge. Die Tabelle zeigt, welcher Fall eine Antwort liefert.

| Revision | Ereignis | Fall A | Fall B |
|---|---|---|---|
| 0 | Ohne frische Bestätigung | offen | offen |
| 1 | Erste Quelle bestätigt A | gültig | offen |
| 2 | Erste Quelle widerspricht bei B | gültig | gültig |
| 3 | Wechsel auf die zweite gelernte Bewertung | gültig | offen |
| 4 | Zuständigkeit für A wechselt zur zweiten Quelle | offen | offen |
| 5 | Zweite Quelle bestätigt A | gültig | offen |
| 6 | Frische Zustimmung für B | gültig | gültig |
| 7 | Entzug der zweiten Zuständigkeit für A | offen | gültig |
| 8 | Rückkehr zur ersten Zuständigkeit für A | offen | gültig |
| 9 | Neue Zustimmung für A | gültig | gültig |

Je sieben ungültige Meldungen wurden ohne Zustandsänderung abgewiesen. Darunter waren eine Nachricht zum alten Lernstand, die falsche Fallbindung, eine Nachricht am Zeitpunkt des Wechsels, ein wiederverwendeter Beleg und ein später eintreffendes altes Urteil bei Rückkehr zum selben Namen. Das Journal schreibt Ereignis und Kopf in derselben SQLite-Transaktion. Ein separater Prozess endet bei jedem Rat nach dem Einfügen des Ereignisses unmittelbar vor der Aktualisierung des Kopfs mit Code 73. Vier weitere frische Prozesse pro Rat lesen die Revisionen 6, 6, 7 und 9. Der erste Wiederanlauf nach dem Abbruch bestätigt auch den unveränderten Ereignisumfang.

## Nachbau und Grenzen

Mit den [Umgebungsvariablen aus GF](PT11GF_RESULTS.md#gegenprüfung-und-nachbau) im Repository ausführen.

```sh
python -B -W error -m unittest test_journal11gi test_guard11gf
python -B -W error scripts/journal11gi.py | cmp docs/evidence/pt11/social11gf/journal11gi.json -
python -I -B -W error docs/evidence/pt11/social11gf/verify_gi.py
```

[Eigene Tests](../tests/test_journal11gi.py) prüfen außerdem eine unterdrückte SQL-Aktualisierung, einen verschwundenen Eintrag und einen weiterhin gültigen Beleg des anderen Falls. Die [Gegenprüfung](../tests/test_guard11gf.py) ließ zwei Schreiber auf demselben Stand beginnen. Genau eine Änderung wurde veröffentlicht. Auch ein früher gültiges Ereignis am falschen Platz wird erkannt.

Die unabhängige Nachrechnung rekonstruiert die Lernstände aus GF sowie Bindungen, Entscheidungen und Ablehnungen aus den Fallbasen. Die reale Prozessunterbrechung prüft der Hauptlauf. Der Host bleibt für die SQLite-Datei, die Bestätigung der Herkunft und die zulässigen Lernstände verantwortlich. Vollständiges Zurücksetzen des Hostspeichers, Stromverlust und Skalierung auf lange Verläufe bleiben offen. Jede Anfrage liest die gesamte Geschichte. Keine automatische Übernahme.

Der zweite vollständige Lauf mit Hashstart 77 erzeugte in 7,383 s erneut alle 7.976 Byte der archivierten Messung. [Gemeinsamer Testnachweis](PT11GF_RESULTS.md#gegenprüfung-und-nachbau).
