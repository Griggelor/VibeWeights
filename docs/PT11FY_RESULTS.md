# PT11FY · Neue Mittel nach beobachtetem Bedarf verteilen

[Vorabplan](PT11FY_PLAN.md) · [Lernkopf](../src/vibeweights/reallocate11fy.py) · [Versuch](../scripts/reallocate11fy.py) · [Gewichte](evidence/pt11/demand11fr/weights.json) · [Prüfung](../tests/test_reallocate11fy.py) · [Daten](evidence/pt11/demand11fr/reallocate11fy.json) · [Nachrechnung](evidence/pt11/demand11fr/verify_fy.py)

**Das Netz plant 467 von 512 verbleibenden Käufen anders als die ursprüngliche FK-Liste.** Der neue Kopf erzielt 83.230 Punkte. Bei gleicher Freigabezeit sind das 376 mehr als die alte Liste, aber nur 61 mehr als die einfache Periodenschätzung. Entfallen die zwei besten Startvorteile, liegen die beiden Abstände bei +106 und −112. Gegen die alte Liste gewinnt der Kopf nur 15 Starts und verliert 17. Das vorab gesetzte Ziel ist verfehlt.

## Lernsignal und Einsatzgrenze

ChatGPT hat im Auftrag des Projektinitiators die Lernumgebung und die Merkmale definiert. Aus den 512 abgeschlossenen FR-Folgen entstehen an 19 Zeitpunkten je acht Prognosebeispiele, insgesamt 77.824. Die 15 neuen Koeffizienten entstehen aus quadratisch regularisierter Regression. Die Eingaben umfassen frühere, kumulierte und jüngste Nachfrage, Periodenschätzung, Glättung, Verteilungsabstand und zeitliche Wechselwirkungen. Lernziel ist der Anteil des Themas an den noch ausstehenden Nutzungen. Die Rechenprobe dreht ausschließlich die späteren Zielwerte je Zeitpunkt um eine Position. Die normale und die gestörte Lösung nutzen dieselben Eingaben. Die Anwendung erhält beide abgetrennten Gewichtsvektoren für den Vergleich. Die unabhängige Nachrechnung rekonstruiert beide bis zur gespeicherten neunten Nachkommastelle.

Ein erster Teil des echten FK-Vorschlags wird nach geschätztem Nutzen je Preiseinheit gebucht. Der zweite Teil des Budgets wird zufällig nach sechs bis vierzehn abgeschlossenen Abschnitten verfügbar. Aus der alten Liste dürfen nur unbezahlte Fragen ersetzt werden. Die Vergleichsgruppe mit vorgezogener Vollzahlung verwendet FK bereits komplett vor der ersten Nutzung. Die zweiteilige FK-Liste muss am Ende bytegenau denselben Rat erzeugen. Ihre Antworten während der Wartezeit zählen mit. Die Bezugsquellen liefern für dieselbe Frage und Handlung jeweils identische Auskünfte.

Auf Starts 560–591 insgesamt 2.984 Ausgabeeinheiten je Weg, davon 1.354 erst im zweiten Abschnitt. In 288 von 384 Wechselverläufen ist die Änderung vor der zweiten Wahl bereits mindestens einen Abschnitt sichtbar. Künftige Informationen und die Kennzeichnung der Wechsel gehen nicht an die Prognose. Von den Profilen profitiert besonders die allmähliche Änderung. Dort erzielt der Kopf 17.057 Punkte gegenüber 16.620 auf der ursprünglichen Liste und 16.818 mit einfacher Periodenwahl. Bei stabiler Verwendung verliert er gegen diese beiden Kontrollen 154 bzw. 205 Punkte.

| Weg | Richtig | Falsch | Offen | Netto | Differenz | Ohne zwei | S / G / N | σ je 640 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| FY immer | 97.826 | 3.649 | 226.205 | 83.230 | — | — | — | 48,05 |
| FK vorgezogen | 98.485 | 3.484 | 225.711 | 84.549 | −1.319 | −1.510 | 10 / 0 / 22 | 48,39 |
| Perioden | 98.109 | 3.735 | 225.836 | 83.169 | 61 | −112 | 16 / 0 / 16 | 49,13 |
| Letzter Abschnitt | 98.037 | 3.736 | 225.907 | 83.093 | 137 | −8 | 15 / 1 / 16 | 49,00 |
| FK-Liste | 98.182 | 3.832 | 225.666 | 82.854 | 376 | 106 | 15 / 0 / 17 | 48,85 |
| Kumuliert | 98.284 | 3.989 | 225.407 | 82.328 | 902 | 668 | 24 / 0 / 8 | 50,05 |
| Ziele gedreht | 97.710 | 3.882 | 226.088 | 82.182 | 1.048 | 832 | 22 / 0 / 10 | 49,43 |
| Alter Bedarf | 98.349 | 4.163 | 225.168 | 81.697 | 1.533 | 1.106 | 22 / 0 / 10 | 50,79 |

Netto entspricht richtigen abzüglich viermal falscher Antworten. Die Differenzen sowie Siege, Gleichstände und Niederlagen beziehen sich auf die erste Zeile gegenüber dem jeweiligen Vergleichsweg. Je Vergleich entfallen bei „ohne zwei“ die beiden günstigsten Startdifferenzen. σ beschreibt die Streuung der 32 Startmittel über jeweils 16 Fälle.

| Weg | Alte Treffer verloren | Selten R / F / O | Ohne Auskunft | Eigenprüfung | Neuunterricht | Späte Einheiten | Geändert | Netto bei 2 / 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| FY immer | 5.413 | 8.937 / 374 / 31.318 | 332 | 1.487 | 330 | 1.354 | 467 | 90.528 / 68.634 |
| FK vorgezogen | 4.914 | 9.028 / 337 / 31.264 | 307 | 1.081 | 414 | 0 | 0 | 91.517 / 70.613 |
| Perioden | 5.268 | 8.954 / 404 / 31.271 | 333 | 1.278 | 383 | 1.354 | 484 | 90.639 / 68.229 |
| Letzter Abschnitt | 5.319 | 8.957 / 406 / 31.266 | 342 | 1.289 | 379 | 1.354 | 484 | 90.565 / 68.149 |
| FK-Liste | 5.064 | 9.000 / 381 / 31.248 | 307 | 1.081 | 414 | 1.354 | 0 | 90.518 / 67.526 |
| Kumuliert | 5.135 | 8.944 / 412 / 31.273 | 370 | 1.068 | 421 | 1.354 | 473 | 90.306 / 66.372 |
| Ziele gedreht | 5.437 | 8.907 / 355 / 31.367 | 399 | 1.519 | 310 | 1.354 | 471 | 89.946 / 66.654 |
| Alter Bedarf | 5.084 | 8.957 / 411 / 31.261 | 376 | 971 | 438 | 1.354 | 477 | 90.023 / 65.045 |

Selten sind Schlüssel mit höchstens zwei Nutzungen im Fall. R, F und O stehen für richtig, falsch und offen. Alte Treffer beziehen sich auf den unveränderten Anfangsstand. „Geändert“ zählt Fälle mit anderem Kauf als auf der ursprünglichen FK-Liste.

Gegenüber der alten Liste verliert die Prognose 356 richtige Anwendungen und verhindert 183 Fehler. Bei zwei statt vier Punkten je Fehler bleiben zehn Punkte Vorsprung. Gegen die einfache Periodenschätzung entstehen dann 111 Punkte Rückstand. Die vorgezogene Vollzahlung liegt beim Hauptpreis um 1.319 Punkte vorn. Die verschobene Zuordnung der Lernziele kostet 1.048 Punkte. Das stützt die Relevanz der gelernten Zuordnung, reicht aber nicht als Nachweis gegenüber den stärksten Kontrollen. [GB](PT11GB_RESULTS.md) prüft, wann die ursprüngliche Auswahl überhaupt wieder geöffnet werden sollte. Keine Änderung der aktiven Population oder des Weltbildkerns.
