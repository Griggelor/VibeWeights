# PT11F · Welche Frage hilft dem anderen Kopf?

21. Dezember 2026 · [Ausgangspunkt PT11E](PT11E_RESULTS.md) · [Entwicklungsjournal](DEVELOPMENT_LOG.md) · [Roadmap](ACTIVE_ROADMAP.md)

**Eine gute Frage kann eine Lücke in der eigenen Erfahrung schließen.** Wenn A fast nur Beispiele mit kleinem z sieht, kann A den anderen Kopf um Beispiele mit starkem Ausschlag in z bitten. A wählt selbst, welche davon es untersuchen will. In der letzten Variante behält A den eigenen Zusammenhang bei und ersetzt nur die fehlende Komponente. Jede Antwort muss die für A zuständige Lehrfunktion bestätigen.

In der letzten Versuchsreihe gewinnt diese automatische Wahl bei unterschiedlichen Lücken 46 von 48 Vergleichen gegen eingeschränktes Alleinlernen. Bei gleicher Lücke erzeugen beide die Ergänzung selbst und gewinnen 48 von 48. Bei vollständigen Beobachtungen bleiben die Ergebnisse exakt gleich. **Ob die Hilfe eines zweiten Kopfes mehr bringt als ein gleich ausgestatteter eigener Fragengenerator, bleibt offen.** Auch die Annahme eines Vorschlags durch den Partner allein ist ein schlechter Maßstab für Lernerfolg.

## Was selbstständig geschieht

- Beide Köpfe bewerten ihre Eingänge, wählen Fragen und lernen lokal. In F5 lernt der Sender zusätzlich aus der Reaktion des anderen. In F6 und F7 erkennt der Empfänger geringe Variation in seiner aktuellen Stichprobe und fordert gezielt Ergänzungen an.
- Eine Frage ist hier ein numerischer Eingang mit drei Werten und einer konstanten Eins. Die Beispiele stammen aus einer künstlichen Welt. Es gibt keinen freien Dialog. Die Lehrfunktion, das Recht auf Antworten, die Lernregel, die Auswahlgrenzen und die Stoppschwellen sind vorgegeben.
- Der Versuchsaufbau kennt die Zuständigkeit beim Unterricht. F4 und F5 testen separat, wie zwei unbekannte Bezeichnungen den eingefrorenen Köpfen zugeordnet werden. Die dabei angefragten Antworten werden gesondert gezählt.

## Gemeinsamer Maßstab und Kosten

Vier getrennte Gruppen mit je 16 neuen Starts aus PT11A spaced96. A erbt einen Schalter, B beginnt unabhängig. A entscheidet nach dem Vorzeichen von 5x−7y+3z. B verwendet in der Reihenfolge der Tabellen 5x−7y−2z, −5x+7y+3z oder x+y−z. Positiv bedeutet jeweils strikt größer als null. Innerhalb eines Starts vergleichen wir die Verfahren auf denselben Aufgaben. Welten, Reihenfolgen und Unterrichtssituationen sind gekoppelt. Die Zahl der Vergleiche ist keine Zahl unabhängiger Stichproben.

Jeder Kopf legt seine acht Fragen vor den Lehrantworten der Runde fest. 24 Runden kosten je Kopf 192 eigene Antworten und 192 lokale Updates. Die Auswahl aus 32 eigenen und acht zusätzlichen Kandidaten kostet 960 Vorhersagen, allein 768 und bei Austausch beider vollständigen Listen 1.536. Auch bei ignorierten Angeboten wird der Vergleichsaufwand berechnet. Zusätzliche Berechnungen für Suche, Rückmeldung und Wiederherstellung sind darin nicht enthalten.

Ein gemeinsamer Treffer verlangt **beide** richtigen Antworten am selben neuen Eingang. Nach 24 Runden gibt es pro Tabellenfeld 16 × 512 = 8.192 Gelegenheiten. Für die vorab festgelegten Leistungsentscheidungen sind je Welt ein positiver Gesamtsaldo und mindestens neun Siege aus 16 Starts nötig. Die Rollenprüfung hat eigene Kriterien. Die JSON-Dateien enthalten je Start auch Zwischenstände, Einzelköpfe und Vergleiche. Spätere Versuche haben neue Starts und eigene vorab festgelegte Kriterien. Ein späterer Erfolg ändert das frühere Urteil nicht.

## F1 · Eigene Unsicherheit als Angebot

[Plan F1–4](PT11F_PLAN.md) · [Daten 901–916](evidence/pt11/questions11f.json)

Der Sender bietet seine acht unsichersten Eingänge an. Der Empfänger bewertet alle Kandidaten mit seinem eigenen Modell. Weitere Verfahren bieten besonders sichere oder räumlich verschiedene Fälle an. Die letzte Spalte summiert beide Köpfe und alle drei Welten.

| Verfahren | Nah | Fern | Andere Regel | Angenommene Partnerfragen |
|---|---:|---:|---:|---:|
| Allein | 7.653 | 7.751 | 7.692 | 0 |
| Zufall | 7.661 | 7.742 | 7.678 | 3.722 |
| Unsicher | 7.657 | 7.713 | 7.664 | 3.832 |
| Sicher | 7.645 | 7.754 | 7.708 | 1.817 |
| Vielfältig | 7.683 | 7.774 | 7.682 | 4.383 |
| Gesamtes Angebot | 7.690 | 7.734 | 7.746 | 9.161 |

Gegen Zufall verliert das Hauptverfahren 4, 29 und 14 gemeinsame Treffer. Gegen Alleinlernen liegen die Abstände bei +4, −38 und −28. Von den 3.832 angenommenen Partnerfragen hätten **1.931** unter der Regel des Senders eine andere Antwort bekommen. Ein fremder Eingang kann lehrreich sein, auch wenn seine fremde Antwort schaden würde.

## F2 · Was bewirkt die Frage unmittelbar?

Nach Abschluss des Lernens vergleichen wir 2.304 Achterblöcke jeweils mit acht rein eigenen Fragen ab exakt demselben Vorzustand. Die Gegenrechnung benötigt zusätzlich 3.832 eigene Lehrantworten. Ihre 128 Prüfsignale je Start bleiben vom Training getrennt. Besser, schlechter und gleich zählen Blöcke nach der Veränderung der Trefferzahl. Die letzten beiden Spalten zählen einzelne geänderte Entscheidungen.

| Welt | Angenommen | Andere Antwort | Besser | Schlechter | Gleich | Treffer gewonnen | Treffer verloren |
|---|---:|---:|---:|---:|---:|---:|---:|
| Nah | 1.565 | 929 | 255 | 263 | 250 | 1.067 | 1.083 |
| Fern | 1.283 | 530 | 229 | 232 | 307 | 854 | 875 |
| Andere Regel | 984 | 472 | 229 | 186 | 353 | 879 | 736 |

Der unmittelbare Saldo beträgt −16, −21 und +143. In der dritten Welt führt der positive Augenblicksbefund trotzdem zu keinem Vorteil am Ende von F1. Die Gegenrechnung prüft einen ganzen Fragenblock. Den Nutzen einer einzelnen Frage kann sie nicht isolieren.

## F3 · Ein Widerruf kann beide Lernwege ändern

Wir entziehen A die erste angenommene Partnerantwort ab Runde neun ohne Ersatz. Ab dem gespeicherten Zustand nach Runde acht lassen wir zuerst die Folgefragen fest und wählen sie im zweiten Durchgang neu. Die beiden mittleren Rundenzahlen zählen abweichende Auswahlen. Die letzten vier Spalten zählen geänderte Abschlussentscheidungen gegenüber dem unbereinigten Lauf.

| Welt | Widerrufe | Runden mit neuer Wahl A | Runden mit neuer Wahl B | Fest A | Fest B | Neuwahl A | Neuwahl B |
|---|---:|---:|---:|---:|---:|---:|---:|
| Nah | 16 | 78 | 70 | 1 | 0 | 25 | 24 |
| Fern | 16 | 72 | 70 | 2 | 0 | 24 | 26 |
| Andere Regel | 16 | 48 | 44 | 0 | 0 | 7 | 31 |

Die Rekonstruktion entspricht in 48 von 48 Fällen einem neuen Unterricht ohne die widerrufene Antwort. Bei festgehaltenen Fragen bleibt B gleich. Bei neuer Auswahl ändern sich insgesamt 81 Entscheidungen von B. Der Einfluss verläuft über die späteren Angebote. Beim Widerruf muss deshalb auch die abhängige Auswahl neu entstehen.

## F4 · Wann reichen die Fragen zur Zuständigkeit?

Die Köpfe wählen für zwei unbekannte Codes Signale, bei denen ihre Vorhersagen stark voneinander abweichen. Nach mindestens zwei und höchstens acht Antworten je Code dürfen sie anhalten, wenn beide Codes dieselbe Zuordnung unterstützen und der Abstand im mittleren quadratischen Fehler jeweils über 0,01 liegt. Pro Welt prüfen wir beide Vertauschungen je Start. Fehlen die Belege einer Seite oder widersprechen sie sich, öffnen sich wieder beide Möglichkeiten.

| Zuordnung | Richtig | Falsch | Offen | Lehrantworten |
|---|---:|---:|---:|---:|
| F4 · Gezielt kurz | 96 | 0 | 0 | 390 |
| F4 · Gezielt vollständig | 95 | 0 | 1 | 1.536 |
| F4 · Zufall kurz | 94 | 0 | 2 | 518 |
| F4 · Zufall vollständig | 93 | 0 | 3 | 1.536 |
| F5 · Gezielt kurz | 96 | 0 | 0 | 384 |
| F5 · Gezielt vollständig | 95 | 0 | 1 | 1.536 |
| F5 · Zufall kurz | 86 | 1 | 9 | 602 |
| F5 · Zufall vollständig | 82 | 0 | 14 | 1.536 |

Gezielte kurze Interviews lösen in F4 alle 96 Fälle mit 390 statt 1.536 Antworten. In der neuen F5-Gruppe genügen 384. Zufällige kurze Interviews liefern in F5 eine falsche Zuordnung. Frühes Anhalten allein bietet keine Sicherheit.

**Gesonderter Geschichtentest.** Mit der vollständigen E3-Kalibrierung von acht Beispielen je Code erreichen die gezielt ermittelten Rollen in der nahen und fernen Welt 11.578 und 11.694 vollständig richtige Fälle von je 12.288. Das entspricht bekannten Rollen. 814 und 686 einzelne Antworten sind falsch, bei vertauschten Rollen 3.816 und 10.918. Die kurzen Interviews wurden hier nicht eingesetzt.

## F5 · Kann der Sender lernen, was der Empfänger möchte?

[Zusatzplan](PT11F_FEEDBACK.md) · [Daten 921–936](evidence/pt11/feedback11f.json)

Der Sender erfährt nur, welche Angebote angenommen wurden. Aus den letzten acht Runden schätzt er die Auswahl mit zehn quadratischen und linearen Merkmalen einschließlich Konstante. Er bietet die sechs bestbewerteten und zwei weitere Punkte an. Pro Sender kommen 23 Anpassungen, 736 Rangwerte und bis zu 192 Rückmeldebits hinzu. Kontrollen verwenden die eigenen Vorlieben oder pro Runde um drei Positionen verschobene Bits.

| Angebot | Annahme Nah | Annahme Fern | Annahme Andere Regel | Treffer Nah | Treffer Fern | Treffer Andere Regel |
|---|---:|---:|---:|---:|---:|---:|
| Gelernt | 1.823 | 1.836 | 1.778 | 7.673 | 7.716 | 7.660 |
| Eigene Auswahl | 1.484 | 1.326 | 1.151 | 7.698 | 7.701 | 7.618 |
| Verschobene Rückmeldung | 1.140 | 1.187 | 1.156 | 7.657 | 7.683 | 7.664 |
| Zufall | 1.291 | 1.262 | 1.242 | 7.667 | 7.702 | 7.634 |
| Allein | 0 | 0 | 0 | 7.668 | 7.702 | 7.637 |
| Vielfältig | 1.742 | 1.598 | 1.151 | 7.685 | 7.698 | 7.625 |

5.437 angenommene Vorschläge gegenüber 3.795 bei Zufall. In jeder Welt und jedem Start steigt die Annahme gegenüber Zufall, eigener Auswahl und verschobener Rückmeldung. Für gemeinsame Abschlusstreffer scheitert die vorab gesetzte Hürde. Gegen die eigene Auswahl fehlen in der nahen Welt 25, gegen verschobene Rückmeldung in der dritten Welt vier Treffer. Nach 96 zusätzlichen Unterrichtsrunden der alten Fächer auf einer **separaten Kopie** verbleiben auf frischen Aufgaben +7, +50 und +48 gegenüber Alleinlernen sowie +6, +15 und +11 gegenüber Zufall.

Nach Widerruf ändern sich je Welt über die 16 Starts in 98 Runden die Fragen von A und in 95 die Angebote von B. Die Fragen von B bleiben gleich. Bei A ändern sich 50 Abschlussentscheidungen. Die absichtlich veralteten Rückmeldungen verursachen gegenüber der korrekten Neuberechnung 51 abweichende Entscheidungen. Beide Richtungen lernen hier getrennt. Ein lokaler Generator mit demselben Kandidatenvorrat und dem eigenen Auswahlgedächtnis könnte das Verfahren nachbilden.

## F6 · Was fehlt in meiner Beobachtung?

[Zusatzplan](PT11F_REQUESTS.md) · [Daten 941–956](evidence/pt11/requests11f.json)

Wir verkleinern die Variation einer Koordinate auf ein Zehntel. In einer Bedingung tauschen die Köpfe nach zwölf Runden ihre Einschränkungen. Der Empfänger erfragt die einzige Achse mit mittlerem Quadrat unter 0,12. Der Sender bietet acht starke Ausschläge an. Der Empfänger nimmt höchstens drei mit Betrag ab 0,6 nach eigener Unsicherheit und füllt mit eigenen Fragen auf. Die lokale Kontrolle setzt die fehlende Koordinate abwechselnd auf −1 und +1. Die freie Wahl kennt keine Quote oder Mindeststärke.

| Unterricht | Allein | Gezielt | Zufall | Falsche Achse | Frei | Erzeugt |
|---|---:|---:|---:|---:|---:|---:|
| Voll · Nah | 7.735 | 7.735 | 7.735 | 7.735 | 7.748 | 7.735 |
| Voll · Fern | 7.698 | 7.698 | 7.698 | 7.698 | 7.736 | 7.698 |
| Voll · Andere Regel | 7.693 | 7.693 | 7.693 | 7.693 | 7.725 | 7.693 |
| Gleiche Lücke · Nah | 7.240 | 7.240 | 7.240 | 7.240 | 7.287 | 7.715 |
| Gleiche Lücke · Fern | 7.023 | 7.023 | 7.023 | 7.023 | 7.094 | 7.721 |
| Gleiche Lücke · Andere Regel | 6.900 | 6.900 | 6.900 | 6.900 | 6.913 | 7.613 |
| Verschiedene Lücken · Nah | 5.491 | 7.478 | 7.462 | 7.156 | 7.360 | 7.574 |
| Verschiedene Lücken · Fern | 5.628 | 7.518 | 7.593 | 7.250 | 7.558 | 7.620 |
| Verschiedene Lücken · Andere Regel | 5.759 | 7.375 | 7.515 | 7.131 | 7.474 | 7.569 |
| Wechsel · Nah | 7.187 | 7.563 | 7.484 | 7.406 | 7.379 | 7.701 |
| Wechsel · Fern | 7.221 | 7.641 | 7.573 | 7.300 | 7.452 | 7.712 |
| Wechsel · Andere Regel | 7.039 | 7.208 | 7.356 | 7.350 | 7.258 | 7.564 |

Bei verschiedenen Lücken gewinnt die gezielte Anfrage 48 von 48 Vergleichen gegen Alleinlernen, beim Wechsel 43 von 48. Zufällige Partnerangebote mit derselben Auswahlregel sind teils besser. Eigene Erzeugung liegt im Saldo in allen sechs Vergleichen vor der Anfrage. Bei vollständiger Beobachtung oder gleicher Lücke bleibt die gezielte Anfrage in Gewichten und Entscheidungen identisch zum Alleinlernen.

In beiden Situationen mit unterschiedlichen Lücken ziehen wir die erste von A angenommene Partnerantwort ab Runde 13 zurück. Alle 96 Rekonstruktionen ab Runde zwölf stimmen mit dem Neutraining überein. A ändert insgesamt 60 Abschlussentscheidungen, B keine.

## F7 · Lässt sich ein Teil der Frage in den eigenen Zusammenhang setzen?

[Zusatzplan](PT11F_DIRECTION.md) · [Daten 961–976](evidence/pt11/direction11f.json)

Die Lücke liegt nun schräg in der yz-Ebene. Aus den zweiten Momenten der 32 eigenen Beobachtungen schätzt jeder Kopf eine Richtung mit geringer Variation. Er sendet die gerundete Richtung und erhält acht passende Eingänge. Aus jedem kann er den Anteil in dieser Richtung in einen eigenen Eingang einsetzen. Wenn weniger als drei Konstruktionen die Mindeststärke erreichen, erzeugt die automatische Variante alle acht Ergänzungen selbst. Ohne erkannte Lücke ignoriert sie die Zusatzkandidaten.

| Unterricht | Allein | Unverändert | Zufallsteil | Partnerteil | Erzeugt | Automatisch |
|---|---:|---:|---:|---:|---:|---:|
| Voll · Nah | 7.742 | 7.742 | 7.742 | 7.742 | 7.742 | 7.742 |
| Voll · Fern | 7.730 | 7.730 | 7.730 | 7.730 | 7.730 | 7.730 |
| Voll · Andere Regel | 7.687 | 7.687 | 7.687 | 7.687 | 7.687 | 7.687 |
| Gleiche Lücke · Nah | 7.001 | 7.001 | 7.001 | 7.001 | 7.535 | 7.535 |
| Gleiche Lücke · Fern | 6.965 | 6.965 | 6.965 | 6.965 | 7.603 | 7.603 |
| Gleiche Lücke · Andere Regel | 7.224 | 7.224 | 7.224 | 7.224 | 7.616 | 7.616 |
| Verschiedene Lücken · Nah | 7.261 | 7.581 | 7.596 | 7.671 | 7.653 | 7.667 |
| Verschiedene Lücken · Fern | 7.331 | 7.677 | 7.636 | 7.683 | 7.658 | 7.680 |
| Verschiedene Lücken · Andere Regel | 6.105 | 7.607 | 7.237 | 7.636 | 7.643 | 7.636 |

- **Verschiedene Lücken.** Automatisch gegen Alleinlernen bringt +406, +349 und +1.531 gemeinsame Treffer bei 15, 15 und 16 Startsiegen. Pro Welt stammen in 767 von 768 Kopfrunden die Ergänzungen vom Partner, in einer aus eigener Erzeugung.
- **Gleiche Lücke.** Alle 768 Kopfrunden je Welt nutzen die eigene Erzeugung. +534, +638 und +392 gemeinsame Treffer. Bei vollständiger Beobachtung bleiben beide Gewichte und Entscheidungen gleich wie beim Alleinlernen.
- **Wert der Partnerkomponente.** Der reine Einbau ohne Ausweichregel gewinnt gegenüber zufälligen Teilen +75, +47 und +399 Treffer. Gegen unveränderte Angebote reicht es in der fernen Welt mit +6 Treffern nur zu sieben Startsiegen. Gegen eigene Erzeugung stehen +18, +25 und −7 bei acht, acht und fünf Siegen. Damit scheitern beide strengeren Kriterien. Der beobachtete Vorteil hängt am Zugang zu fehlender Variation. Die Wahl der Quelle folgt einer festen Regel.

## Schutz des Weltbildkerns und Grenzen

Die gemeinsame Basis bleibt eingefroren. Jeder Kopf ändert fünf eigene Ausgabegewichte und vier private Werte. Der Versuch prüft die vollständige Basis und je Start 256 alte Entscheidungen aus jedem von vier Fächern vor und nach dem Unterricht. **Alle 65.536 geprüften Altentscheidungen bleiben gleich.** Die spätere F5-Kopie dient einem getrennten Belastungstest. Die Messung gilt für diese Architektur und diese Aufgaben.

Der Host verwaltet Herkunft, Runde, Rollen, Eingangsvorrat und bisherigen Verlauf. Nur die ausgewählten Eingänge erreichen den Empfänger. In F1 werden alle 1.152 fehlerhaften Eingangsprüfungen abgewiesen. Die Auswahl kann Vorlieben verraten, eine Richtungsanfrage eine Eigenschaft der Beobachtungen. Die Versuche setzen einen vertrauenswürdigen Host voraus. Eine eigene Bestätigung ist für jedes Training nötig. Die Rücknahme direkter Belege wurde in F3, F5 und F6 geprüft. Für zusammengesetzte F7-Fragen fehlt ein eigener Widerrufsversuch.

**Entscheidung.** Die Vorschule bleibt aktiv. Keine autonome Freigabe und kein Übergang in Klasse eins. PT11G sollte nur realisierbare Situationen zulassen, abgelehnte Anfragen mitzählen und eine begrenzte Lehrquelle einsetzen. Die Köpfe sollen die Quelle anhand des späteren eigenen Lerngewinns auf getrennten Aufgaben auswählen. Gegen einen lokalen Generator mit demselben Budget auf neuen Starts prüfen. Die Abschlussprüfung bleibt für die Auswahl gesperrt.

## Reproduktion mit Python 3.12

Die [GitHub-Prüfung](../.github/workflows/pt11f.yml) erzeugt alle vier Berichte neu und vergleicht sie bytegenau. Vier zweite Implementierungen rechnen aus den erzeugten Unterrichtsprotokollen 2.688 Verläufe mit 1.032.192 lokalen Updates und 2.752.512 binären Abschlussentscheidungen nach. Die größte absolute Abweichung der nachgerechneten Gewichte liegt unter 7 × 10⁻¹⁵. Die Protokolle entstehen lokal im temporären Verzeichnis. Die vier JSON-Dateien enthalten die zusammengefassten Messungen pro Start und Prüfsummen. Eine weitere Prüfung berechnet die sieben Tabellen aus den JSON-Dateien.

```bash
set -eu
export PYTHONPATH=src
work=$(mktemp -d)
python -m unittest discover -s tests -p 'test_*11*.py'
for t in questions11f feedback11f requests11f direction11f
do
  python "scripts/trial_$t.py" --journal-dir "$work/$t" > "$work/$t.json"
  cmp "$work/$t.json" "docs/evidence/pt11/$t.json"
done
python tests/replay11f.py --journal-dir "$work/questions11f" --report docs/evidence/pt11/questions11f.json
python tests/replay_feedback11f.py --journal-dir "$work/feedback11f"
python tests/replay_requests11f.py --journal-dir "$work/requests11f"
python tests/replay_direction11f.py --journal-dir "$work/direction11f"
python tests/check_tables11f.py
```
