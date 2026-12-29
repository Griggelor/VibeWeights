# PT11GB · Wann lohnt sich ein neuer Plan?

[Vorabplan](PT11GB_PLAN.md) · [Entscheidung](../src/vibeweights/retarget11gb.py) · [Versuch](../scripts/retarget11gb.py) · [Gegenproben](../tests/test_retarget11gb.py) · [Daten](evidence/pt11/demand11fr/retarget11gb.json) · [Nachrechnung](evidence/pt11/demand11fr/verify_gb.py)

**Das Umschalten nach beobachtetem Bedarf verbessert die ursprüngliche Liste in beiden Summen. Die einfachere Umschaltung mit Periodenhäufigkeiten bleibt um zwei bzw. 36 Punkte vorn.** Der erlernte Vorhersagekopf rechtfertigt damit keinen neuen Standard. Die beiden günstigen Summen gegenüber FK beruhen auf weniger Fehlern bei weniger richtigen Auskünften.

## Was wird verglichen?

Der Projektinitiator verlangt, dass der Lernende seine knappen Mittel selbst einsetzt. ChatGPT hat die zwei Nachfrageverläufe und die Freigaberegel entworfen. Die 15 gelernten [FY-Gewichte](evidence/pt11/demand11fr/weights.json) bleiben eingefroren. GB schätzt den aktuellen Bedarf anhand der tatsächlich eingetroffenen Nutzungen. Zum Zeitpunkt des zweiten Budgets übernimmt der Lernende den neuen Plan nur dann, wenn die Anfangsperiode nach [FR](PT11FR_RESULTS.md) weniger als die Hälfte der Wahrscheinlichkeit trägt. Eine alte Warnung kann ihre Geltung verlieren. Der Versuch rechnet alle Wege aus und prüft je Fall, ob das Ergebnis des gewählten Wegs genau dem vorgesehenen Vergleich entspricht. Die Regel spart hier keine gemessene Rechenzeit.

Je Verteilung 32 Starts von 672 bis 703 mit 16 Fällen zu je 640 Nutzungen. Ein Satz zufälliger Ziehungen bestimmt beide Verteilungen. Beide teilen Beginn, Dauer, Welten, Erstkäufe, Rückmeldungen zu denselben Handlungen und zweite Zahlungsfrist nach sechs bis vierzehn Abschnitten. Nur die Rollennachfrage der geänderten Nutzungen unterscheidet sich. Das sind 32 gepaarte Starts. Die Lernenden sehen vor der Wahl weder den geplanten Wechsel noch künftige Fragen und Wahrheiten. Je Weg 3.012 bezahlte Einheiten, davon 1.383 erst zum zweiten Termin. Die Referenz ist der zeitlich geteilte FK-Kauf aus [FY](PT11FY_RESULTS.md). Ein früher bezahlter vollständiger FK-Kauf hatte dort einen Zeitvorteil.

## Welten und Rollen ändern sich

GB öffnet 285 von 512 Listen und kauft in 260 Fällen anders. Ohne diese Bedingung ändert FY 439 Listen. Gegen den ursprünglichen Plan gehen 489 Treffer verloren und 281 Fehler entfallen. Gegen die durchgehende Prognose gewinnt GB häufiger, verliert aber in der Summe 39 Punkte. Der knappe Vorteil gegenüber dem alten Plan bei Fehlerpreis zwei beträgt 73 Punkte.

| Weg | Richtig | Falsch | Offen | Netto | Differenz | Ohne zwei | S / G / N | σ je 640 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GB mit FY | 92.955 | 3.682 | 231.043 | 78.227 | — | — | — | 28,59 |
| FY immer | 92.866 | 3.650 | 231.164 | 78.266 | −39 | −155 | 20 / 2 / 10 | 29,08 |
| GB mit Perioden | 92.977 | 3.687 | 231.016 | 78.229 | −2 | −22 | 7 / 20 / 5 | 28,53 |
| Perioden | 93.163 | 3.861 | 230.656 | 77.719 | 508 | 274 | 18 / 0 / 14 | 28,20 |
| FK-Liste | 93.444 | 3.963 | 230.273 | 77.592 | 635 | 289 | 16 / 1 / 15 | 29,90 |

Netto entspricht richtigen abzüglich viermal falscher Antworten. Die Differenzen sowie Siege, Gleichstände und Niederlagen beziehen sich auf die erste Zeile gegenüber dem jeweiligen Vergleichsweg. Je Vergleich entfallen bei „ohne zwei“ die beiden günstigsten Startdifferenzen. σ beschreibt die Streuung der 32 Startmittel über jeweils 16 Fälle.

| Weg | Alte Treffer verloren | Selten R / F / O | Ohne Auskunft | Eigenprüfung | Neuunterricht | Späte Einheiten | Geändert | Netto bei 2 / 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GB mit FY | 6.343 | 8.438 / 422 / 32.138 | 318 | 1.384 | 343 | 1.383 | 260 | 85.591 / 63.499 |
| FY immer | 6.427 | 8.428 / 428 / 32.142 | 312 | 1.487 | 325 | 1.383 | 439 | 85.566 / 63.666 |
| GB mit Perioden | 6.341 | 8.439 / 426 / 32.133 | 317 | 1.357 | 350 | 1.383 | 263 | 85.603 / 63.481 |
| Perioden | 6.241 | 8.449 / 444 / 32.105 | 317 | 1.255 | 381 | 1.383 | 470 | 85.441 / 62.275 |
| FK-Liste | 5.914 | 8.472 / 399 / 32.127 | 313 | 1.126 | 391 | 1.383 | 0 | 85.518 / 61.740 |

Selten sind Schlüssel mit höchstens zwei Nutzungen im Fall. R, F und O stehen für richtig, falsch und offen. Alte Treffer beziehen sich auf den unveränderten Anfangsstand. „Geändert“ zählt Fälle mit anderem Kauf als auf der ursprünglichen FK-Liste.

## Nur die Welthäufigkeiten ändern sich

280 Listen werden geöffnet, 265 anders ausgeführt. Die durchgehende Prognose ändert 449. GB gibt gegenüber der alten Liste 239 richtige und 106 falsche Antworten weniger. Bei zwei Punkten pro Fehler liegt GB um 27 Punkte hinter der Liste. Bei vier Punkten pro Fehler bleibt ein Vorsprung in der Summe, der nach Weglassen der zwei besten Starts verschwindet. Anders als bei gleichzeitigem Rollenwechsel schlägt GB jetzt die durchgehende Prognose. Auch hier reicht es nicht gegen die einfache Freigabe mit Periodenhäufigkeiten.

| Weg | Richtig | Falsch | Offen | Netto | Differenz | Ohne zwei | S / G / N | σ je 640 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GB mit FY | 98.360 | 3.360 | 225.960 | 84.920 | — | — | — | 28,28 |
| GB mit Perioden | 98.492 | 3.384 | 225.804 | 84.956 | −36 | −76 | 9 / 8 / 15 | 28,37 |
| Perioden | 98.663 | 3.467 | 225.550 | 84.795 | 125 | 23 | 18 / 0 / 14 | 28,23 |
| FK-Liste | 98.599 | 3.466 | 225.615 | 84.735 | 185 | −88 | 15 / 1 / 16 | 28,01 |
| FY immer | 98.244 | 3.385 | 226.051 | 84.704 | 216 | 89 | 20 / 1 / 11 | 28,49 |

Netto entspricht richtigen abzüglich viermal falscher Antworten. Die Differenzen sowie Siege, Gleichstände und Niederlagen beziehen sich auf die erste Zeile gegenüber dem jeweiligen Vergleichsweg. Je Vergleich entfallen bei „ohne zwei“ die beiden günstigsten Startdifferenzen. σ beschreibt die Streuung der 32 Startmittel über jeweils 16 Fälle.

| Weg | Alte Treffer verloren | Selten R / F / O | Ohne Auskunft | Eigenprüfung | Neuunterricht | Späte Einheiten | Geändert | Netto bei 2 / 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GB mit FY | 6.755 | 7.270 / 415 / 30.783 | 333 | 1.315 | 345 | 1.383 | 265 | 91.640 / 71.480 |
| GB mit Perioden | 6.676 | 7.283 / 433 / 30.752 | 333 | 1.229 | 361 | 1.383 | 267 | 91.724 / 71.420 |
| Perioden | 6.597 | 7.297 / 462 / 30.709 | 334 | 1.121 | 393 | 1.383 | 479 | 91.729 / 70.927 |
| FK-Liste | 6.584 | 7.291 / 411 / 30.766 | 313 | 1.126 | 391 | 1.383 | 0 | 91.667 / 70.871 |
| FY immer | 6.861 | 7.260 / 407 / 30.801 | 331 | 1.417 | 328 | 1.383 | 449 | 91.474 / 71.164 |

Selten sind Schlüssel mit höchstens zwei Nutzungen im Fall. R, F und O stehen für richtig, falsch und offen. Alte Treffer beziehen sich auf den unveränderten Anfangsstand. „Geändert“ zählt Fälle mit anderem Kauf als auf der ursprünglichen FK-Liste.

## Gegenprüfung und Folgerung

Die Tests vergleichen alle vier Verlaufsformen bei identischen Welten und Zeitpunkten, erzwingen in demselben Fenster die Folge Beibehalten, Öffnen und wieder Beibehalten und verändern gezielt die zurückgegebene Ausgangsliste. Der vollständige Versuch lief bei geändertem Hash-Start bytegleich. Die unabhängige Nachrechnung prüft beide Vergleichsreihen und weist 23 Verfälschungen ab.

Die Wahrscheinlichkeit eines Wechsels sagt wenig über den Nutzen einer konkreten neuen Frage aus. Bei seltenen Zuordnungen liefert GB in beiden Reihen weniger richtige Antworten und mehr Fehler als die ursprüngliche Liste. Für [GC](BACKLOG.md#nächste-arbeitspakete) den erwarteten Nutzen des Wechsels einer Handlung und die Alternative des Nichtkaufs prüfen. Die drei Entscheidungen „ändert sich der Bedarf?“, „welche Frage dürfte helfen?“ und „lohnt die Ausgabe jetzt?“ bleiben getrennt prüfbar. Keine Aktivierung. Die Arbeitskopien haben keinen Schreibweg zur aktiven Population oder zum Weltbildkern.
