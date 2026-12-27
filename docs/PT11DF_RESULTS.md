# PT11DF · Was passiert ohne garantierte Paarung?

[Festlegung](PT11DF_PLAN.md) · [Kopf](../src/vibeweights/open11df.py) · [Aufgaben](../scripts/scenes11df.py) · [Messdaten](evidence/pt11/matching11df/matching.json) · [Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52114371565) · [Nachbau](COURSE11DF.md)

**Die Wortnähe allein trägt die Freigabe nicht.** Der direkte Transfer aus [DE](PT11DE_RESULTS.md) hatte bei zwei bekannten Paaren einen Vorteil gegenüber der Schreibweise. Er ging bei unvollständiger Zuordnung verloren. Der Empfänger bekommt strukturierte Rollen und zwei gegenläufige Regeln. Jedes fremde Verb kann zu einer der beiden Regeln oder zu keiner gehören. Das gilt auch bei mehreren Beobachtungen. Die Personen, Richtung, Anfrage und die Klassen aus dem bisherigen Unterricht bleiben bekannt.

## Vergleich bei gleicher Reichweite

16 neue Gruppen, 64 Verben, insgesamt 1.024 abgeleitete Präsentationen. Das sind keine 1.024 unabhängigen Wortproben. Bei vorab gewählten 75 % gibt jede Methode 768 Antworten. Die Rangfolge verwendet die stärkste Klasse und bei gleicher Stärke eine deterministische Eingabeprüfsumme. Kein erzwungener Klassengleichstand in dieser Spalte. Eine falsche Ja/Nein-Aussage zählt auch als Fehler.

| Wortzuordnung | Richtig | Falsch | Davon unbegründetes Ja oder Nein |
|---|---:|---:|---:|
| R2 mit leerer Option | 506 | 262 | 40 |
| R2 erzwungen | 510 | 258 | 160 |
| Nur wörtlich | 426 | 342 | 0 |
| Verschobene Vektoren | 512 | 256 | 16 |
| Zeichenfolgen | 530 | 238 | 12 |

Der Kopf standardisiert die Ähnlichkeit in beiden Richtungen relativ zu 53 festen Hintergrundwörtern. Ist das geprüfte Wort selbst darunter, entfallen seine Selbstähnlichkeit und damit ein Vergleichswert. Die Abbildung auf Massen über mögliche Zuordnungen ist eine unkalibrierte Annahme. Die Klassentabelle aus 128 eigenen Lehrbeispielen führt die aktivierten Regeln zusammen. Eine offene Sachlage oder ein Widerspruch sind gelernte Antworten. Eine Enthaltung sagt, dass die Antwort unbestimmt ist. Die leere Option verhindert hier 120 falsche Festlegungen gegenüber Zwang, bleibt aber hinter den Vergleichsverfahren zurück.

## Einzelabruf

Mit fester Schwelle 0,8 entstehen 520 richtige und 308 falsche Aussagen bei 196 Enthaltungen. 40 Ja/Nein-Aussagen sind falsch, 356 nötige Schlüsse fehlen. Wörtlich stimmen alle 128. Mit einem zusätzlichen Fremdverb gelingen nur 54 von 256, 110 sind falsch, 92 bleiben unbeantwortet. Unter 16 absichtlich mehrdeutigen Proben gab es 16 Festlegungen, darunter zwei Ja/Nein-Antworten. Die Methode besteht keines der beiden Freigabekriterien. Auch die 16 Proben sind nur acht Wörter mit zwei Fragevorzeichen.

**Prüfungen.** Reihenfolge der Beobachtungen vertauscht. Ein Grenzfall mit extremer Ähnlichkeit zeigte, dass eine fremde Zuordnung eine wörtliche Übereinstimmung verdrängen konnte. Wörtliche Übereinstimmung hat in diesem Versuchsmodell jetzt Vorrang. Die Gegenrechnung für umgekehrte Anfragen wurde gegen unabhängige Fälle korrigiert. Alle Messungen erfolgten nach diesen Korrekturen. Der vorherige DE-Test lief vor DF erneut. Die Bewertungsfunktion hat Zugriff auf die Lösungen, die Auswahl hat ihn nicht.

**Folge.** [DG](PT11DG_RESULTS.md) trennt Rollenfehler von Wortfehlern. [DH](PT11DH_RESULTS.md) prüft, welche Information für einen Schluss wirklich fehlt.
