# PT11GC · Welche Frage ist ihre Kosten wert?

[Vorabplan](PT11GC_PLAN.md) · [Kopf und gemeinsame Auswahl](../src/vibeweights/choice11gc.py) · [Labor](../scripts/choice11gc.py) · [Unterricht](evidence/pt11/choice11gc/training11gc.json) · [Anwendungsköpfe](evidence/pt11/choice11gc/model11gc.json) · [Rohdaten](evidence/pt11/choice11gc/choice11gc.json) · [Nachrechnung](evidence/pt11/choice11gc/verify_gc.py)

**GC lernt aus den Folgen einer einzigen ausgeführten Entscheidung pro Fall und verzichtet bei geringem erwartetem Ertrag auf weitere Fragen.** Bei späterem Zufluss spart der Kopf 576 von 2.941 Ausgabeeinheiten und erreicht gegenüber der FK-Liste 294 zusätzliche Nettopunkte. Gegen die einfachere kumulierte Bedarfsschätzung fehlen 14. Bei sofortigem Zufluss beträgt der Rückstand 362 Punkte. Weder bei freiwilliger noch bei gleicher Ausgabe ist die vorher geforderte Überlegenheit erreicht. Keine Aktivierung.

## Was entsteht aus Erfahrung?

Der Projektinitiator verlangt eigenständiges Lernen, Ressourcenwahl und einen geschützten Weltbildkern. ChatGPT hat Handlungsmöglichkeiten, Versuchsbedingungen, Gebühren, Merkmale und Prüfregeln entworfen. Die Koeffizienten entstehen aus den späteren Wirkungen des tatsächlich ausgeführten Weges. Die Anwendung wird in einem eigenen Python-Prozess mit abgetrennten Gewichten gestartet. Sie liest weder die Unterrichtstabelle noch die verspäteten Einzelurteile. Übergeordnete Identitäts- und Herkunftsbestätigungen bleiben Aufgabe des Hosts.

1. **Ausgangswahl.** FK liefert einen Vorschlag für gemeldete Zweifel und eigene Prüfungen. In allen Wegen wird zuerst derselbe Teil wie in FY gekauft. Bereits bezahlte Fragen bleiben gebunden. Die übrigen Positionen können kostenfrei stehen bleiben oder schweigen, wie in der freien Ausgangswahl festgelegt. Eine zulässige Prüfung kostet eins, neuer Unterricht zwei. Auch ein Ausfall kostet. Der Fallpreis ist der ursprüngliche FK-Betrag von höchstens sechs Einheiten.
2. **Unterricht.** 48 Starts 704–751, je vier Lehrgeschichten und vier Rückmeldungsprofile. 407 Fälle erhalten das Restbudget sofort, 361 später. 296 zufällige Erkundungen, 171 Käufe nach Periodenschätzung, 166 Verzichte und 135 Fortsetzungen der FK-Liste. 4.013 von 4.459 möglichen Einheiten bezahlt. Ein kontrollierter Zufallsmechanismus verteilt die Lerngelegenheiten. Erst im späteren Einsatz entscheidet der gelernte Kopf selbst.
3. **Rückmeldung.** 30.797 auswertbare Positionen mit Handlungsmöglichkeiten, davon 26.434 nach der Entscheidung tatsächlich genutzt. Bei jeder genutzten Position entfällt unabhängig etwa ein Viertel der Rückmeldungen. Nur eine Beobachtung pro Position, auch bei wiederholter Verwendung. 19.814 Rückmeldungen zu Beibehalten, Prüfen und Neuunterricht. Ein ausgefallener Bericht trägt keinen Lernwert bei. Eine bewusst unbeantwortete Anwendung nach einer bezahlten Handlung liefert null. Das planmäßige kostenlose Schweigen hat von vornherein den Wert null. Auskünfte werden mit +1 oder −4 bewertet. Das simulierte Urteil wird erst nach dem nächsten Vorgang freigegeben, der letzte Vorgang nach Unterrichtsschluss. Belegkennung, Position, Frage, Handlung und Ausgabe müssen passen. Doppelte und verfrühte Urteile werden vor dem Eintragen abgewiesen.
4. **Schätzung.** Drei getrennte lineare Regressionen mit je 22 Merkmalen, Rundung der Eingänge auf 1/128, quadratische Strafe vier, Rundung der Koeffizienten auf neun Dezimalstellen. Neben FA-Merkmalen sind eigene Prüfungen, frühere Bewertungen, der Anteil strittiger Fälle und die beobachteten Bestätigungen und Rücknahmen sichtbar. Die Wahl erhält keine Profil- oder Startkennung. Die selbst ausgeführte Handlung bestimmt, welche Beobachtungen überhaupt vorliegen. Eine zufällige Erkundung garantiert keine gleichmäßige Abdeckung. Die Differenz zweier Schätzungen ist kein beobachteter kausaler Effekt einer ungekauften Alternative. Als Gegenprobe werden die erzielten Werte innerhalb jeder Handlung um eine Position verschoben.
5. **Wahl.** Vom geschätzten Wert einer kostenpflichtigen Handlung wird der Wert der bereits verfügbaren Alternative abgezogen. Entscheidend ist der erwartete Ertrag über die verbliebenen Anwendungen. Dafür verwendet der Kopf vor der ersten Nutzung die frühere Themenverteilung und später die FY-Prognose. Die erwarteten Anwendungen je Schlüssel folgen dem gleichverteilten Abruf aus 20 Schlüsseln pro Thema in dieser Lehrwelt. Unter der Obergrenze wählt die Optimierung die beste Kombination nach Abzug der Gebühren. Bei Wertgleichheit gewinnt die billigere Wahl. Die Kontrolle mit exakter Ausgabe vergleicht dieselben Handlungsmöglichkeiten ohne freiwilligen Rest. Das Verfahren legt keine allgemeine Zahl künftiger Lerngelegenheiten fest.

| Eigene Handlung | Richtig | Unbeantwortet | Falsch |
|---|---:|---:|---:|
| Beibehalten | 16.898 | 0 | 637 |
| Prüfen | 1.129 | 711 | 13 |
| Neuunterricht | 337 | 53 | 36 |

## Faire Vergleiche

32 Prüfstarts 752–783. Je 16 Fälle mit 20 Abschnitten zu je 32 Anwendungen. Zu gleichen Anteilen stabile Nutzung, kleine Änderung mit 20 Prozent Umkehranteil, kurze Umkehr für zwei Abschnitte und wiederkehrende Umkehr für drei von sechs Abschnitten. Beginn nach vier bis neun Abschnitten. Die Zahlungen erfolgen entweder komplett vor der ersten Anwendung oder der Rest wird nach sechs bis vierzehn abgeschlossenen Abschnitten verfügbar. Alle 512 Fälle erscheinen in beiden Bedingungen mit denselben Zufallsziehungen. Die 327.680 Anwendungen jeder Bedingung sind keine unabhängigen Versuche.

Die FK-Liste wird nur zeitlich aufgeteilt. „Direkt“ nutzt die früheren FA/FE-Werte. „Stopp“ hält nach dem gemeinsamen Erstkauf an. „Verdreht“ verwendet den verschobenen Unterricht. „Ohne Gebühr“ optimiert ohne Preisabzug unter der Obergrenze, die Auswertung zieht den tatsächlichen Preis ab. Die letzten neun Wege verbrauchen jeweils den vollen Betrag. „Bedingt“ bezeichnet die GB-Freigabe nach aktueller Veränderungswahrscheinlichkeit. Vor der ersten Beobachtung sind mehrere Verfahren absichtlich identisch. Bei demselben Plan im selben Fall wird nur eine Arbeitskopie berechnet. Jeder Weg trägt die Kosten seiner vollständigen eigenen Auswahl.

Netto sind richtige Anwendungen abzüglich viermal falscher Anwendungen und der tatsächlichen Kosten. Der Fallbeste kennt nachträglich die Ergebnisse aller 14 Wege. Er steht bei der Wahl nicht zur Verfügung. Die Differenz Δ und Siege und Niederlagen vergleichen GC frei mit dem Weg in der jeweiligen Zeile. „Ohne zwei“ entfernt die zwei größten Startvorteile je Vergleich. σ ist die Streuung der 32 Startmittel über jeweils 16 Fälle. Die zweite Tabelle zeigt alte verlorene Treffer, Schlüssel mit höchstens zwei Nutzungen als richtig, falsch und offen sowie tatsächlich andere Käufe und Ausgaben relativ zur FK-Liste. „Erstmals“ ist der mittlere erste Abschnitt mit anderer Antwort bei überhaupt wirksamen Änderungen, gezählt ab eins. Die letzten Werte verwenden Fehlerpreise zwei und acht. Die vierte Tabelle vergleicht nur exakt gleich teure Pläne gegen GC fest. Dort fällt der Preis aus der Differenz heraus.

## Sofort verfügbare Mittel

129 von 512 Fällen lassen Geld übrig, 40 verzichten auf den gesamten Rest. Gegenüber der FK-Liste 2.676 gewonnene und 735 verlorene richtige Antworten, zugleich 528 zusätzliche Fehler. Die 190 eingesparten Einheiten reichen für 19 zusätzliche Nettopunkte. Ohne Kostenabzug fehlen 171. Die kumulierte Kontrolle startet hier mit der früheren Nachfrage und liegt nach Kosten um 362 vorn.

| Weg | Richtig | Falsch | Offen | Bezahlt | Netto | Abstand zum Fallbesten | Δ | Ohne zwei | S ∶ N | σ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| GC frei | 112.424 | 4.479 | 210.777 | 2.751 | 91.757 | 4.003 | — | — | — | 42,15 |
| Direkt frei | 112.061 | 4.359 | 211.260 | 2.661 | 91.964 | 3.796 | −207 | −499 | 15 ∶ 17 | 41,90 |
| Stopp | 109.464 | 4.614 | 213.602 | 1.627 | 89.381 | 6.379 | 2.376 | 1.659 | 24 ∶ 8 | 40,98 |
| Verdreht frei | 111.741 | 5.232 | 210.707 | 2.837 | 87.976 | 7.784 | 3.781 | 2.551 | 25 ∶ 7 | 43,98 |
| Ohne Gebühr | 112.457 | 4.473 | 210.750 | 2.941 | 91.624 | 4.136 | 133 | −68 | 22 ∶ 7 | 42,57 |
| GC fest | 112.457 | 4.473 | 210.750 | 2.941 | 91.624 | 4.136 | 133 | −68 | 22 ∶ 7 | 42,57 |
| FK-Liste | 110.483 | 3.951 | 213.246 | 2.941 | 91.738 | 4.022 | 19 | −288 | 16 ∶ 16 | 42,42 |
| Perioden | 112.120 | 4.265 | 211.295 | 2.941 | 92.119 | 3.641 | −362 | −656 | 14 ∶ 18 | 41,64 |
| Bedingt Perioden | 110.483 | 3.951 | 213.246 | 2.941 | 91.738 | 4.022 | 19 | −288 | 16 ∶ 16 | 42,42 |
| FY | 112.120 | 4.265 | 211.295 | 2.941 | 92.119 | 3.641 | −362 | −656 | 14 ∶ 18 | 41,64 |
| Bedingt FY | 110.483 | 3.951 | 213.246 | 2.941 | 91.738 | 4.022 | 19 | −288 | 16 ∶ 16 | 42,42 |
| Kumuliert | 112.120 | 4.265 | 211.295 | 2.941 | 92.119 | 3.641 | −362 | −656 | 14 ∶ 18 | 41,64 |
| Jüngster Abschnitt | 112.120 | 4.265 | 211.295 | 2.941 | 92.119 | 3.641 | −362 | −656 | 14 ∶ 18 | 41,64 |
| Verdreht fest | 111.751 | 5.241 | 210.688 | 2.941 | 87.846 | 7.914 | 3.911 | 2.681 | 25 ∶ 7 | 44,08 |

| Weg | Alt verloren | Selten R · F · O | Ausfälle | Eigenprüfung | Neuunterricht | Geändert | Wirksam | Erstmals | Preis 2 · 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| GC frei | 5.429 | 8.149 · 533 · 34.221 | 261 | 470 | 577 | 479 | 379 | 3,54 | 100.715 · 73.841 |
| Direkt frei | 5.102 | 8.145 · 527 · 34.231 | 249 | 610 | 477 | 472 | 350 | 4,39 | 100.682 · 74.528 |
| Stopp | 6.576 | 8.123 · 564 · 34.216 | 147 | 273 | 327 | 512 | 335 | 5,08 | 98.609 · 70.925 |
| Verdreht frei | 5.025 | 8.162 · 578 · 34.163 | 302 | 273 | 450 | 508 | 408 | 3,28 | 98.440 · 67.048 |
| Ohne Gebühr | 5.437 | 8.148 · 527 · 34.228 | 279 | 593 | 601 | 476 | 389 | 3,38 | 100.570 · 73.732 |
| GC fest | 5.437 | 8.148 · 527 · 34.228 | 279 | 593 | 601 | 476 | 389 | 3,38 | 100.570 · 73.732 |
| FK-Liste | 6.041 | 8.147 · 441 · 34.315 | 289 | 1.125 | 419 | 0 | 0 | — | 99.640 · 75.934 |
| Perioden | 5.081 | 8.139 · 487 · 34.277 | 289 | 813 | 499 | 460 | 351 | 4,16 | 100.649 · 75.059 |
| Bedingt Perioden | 6.041 | 8.147 · 441 · 34.315 | 289 | 1.125 | 419 | 0 | 0 | — | 99.640 · 75.934 |
| FY | 5.081 | 8.139 · 487 · 34.277 | 289 | 813 | 499 | 460 | 351 | 4,16 | 100.649 · 75.059 |
| Bedingt FY | 6.041 | 8.147 · 441 · 34.315 | 289 | 1.125 | 419 | 0 | 0 | — | 99.640 · 75.934 |
| Kumuliert | 5.081 | 8.139 · 487 · 34.277 | 289 | 813 | 499 | 460 | 351 | 4,16 | 100.649 · 75.059 |
| Jüngster Abschnitt | 5.081 | 8.139 · 487 · 34.277 | 289 | 813 | 499 | 460 | 351 | 4,16 | 100.649 · 75.059 |
| Verdreht fest | 5.049 | 8.151 · 578 · 34.174 | 319 | 335 | 466 | 505 | 412 | 3,23 | 98.328 · 66.882 |

| Weg | Stabil | Klein | Kurz | Wiederkehrend |
|---|---:|---:|---:|---:|
| GC frei | 25.421 | 23.892 | 24.227 | 18.217 |
| Direkt frei | 25.426 | 24.162 | 24.238 | 18.138 |
| Stopp | 24.710 | 23.361 | 23.633 | 17.677 |
| GC fest | 25.341 | 23.869 | 24.196 | 18.218 |
| FK-Liste | 25.238 | 23.984 | 24.198 | 18.318 |
| FY | 25.429 | 24.284 | 24.167 | 18.239 |
| Kumuliert | 25.429 | 24.284 | 24.167 | 18.239 |

| Kontrolle | Δ fest | Ohne zwei | Siege | Niederlagen |
|---|---:|---:|---:|---:|
| FK-Liste | −114 | −414 | 17 | 15 |
| Perioden | −495 | −798 | 13 | 19 |
| Bedingt Perioden | −114 | −414 | 17 | 15 |
| FY | −495 | −798 | 13 | 19 |
| Bedingt FY | −114 | −414 | 17 | 15 |
| Kumuliert | −495 | −798 | 13 | 19 |
| Jüngster Abschnitt | −495 | −798 | 13 | 19 |
| Verdreht fest | 3.778 | 2.564 | 24 | 8 |

## Später eintreffende Mittel

317 Fälle lassen einen Rest, davon verzichten 152 ganz auf die zweite Zahlung. GC gibt 738 der verbleibenden 1.314 Einheiten aus. Es ändert 494 Käufe gegenüber der Liste, aber nur 315 führen zu einer anderen beobachteten Ausgabe. 896 gewonnene und 434 verlorene richtige Antworten bei 186 zusätzlichen Fehlern. Ohne Gebühren ergibt sich gegenüber der FK-Liste ein Rückstand von 282. Erst bei einem Wert von mehr als 282/576 Punkten je eingesparter Einheit entsteht ein Nettovorteil. Gegenüber kumulierter Planung fehlen ohne Gebühren 590 und mit Gebühren 14 Punkte. Das Vorabziel verfehlt auch die preisgleiche GC-Wahl. Gegenüber dem verdrehten Unterricht bleibt ein deutlicher Vorsprung. Das belegt, dass die Zuordnung der eigenen Wirkungen die Wahl verbessert.

| Weg | Richtig | Falsch | Offen | Bezahlt | Netto | Abstand zum Fallbesten | Δ | Ohne zwei | S ∶ N | σ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| GC frei | 110.378 | 4.443 | 212.859 | 2.365 | 90.241 | 2.237 | — | — | — | 41,52 |
| Direkt frei | 109.665 | 4.358 | 213.657 | 2.496 | 89.737 | 2.741 | 504 | 188 | 20 ∶ 12 | 41,03 |
| Stopp | 109.464 | 4.614 | 213.602 | 1.627 | 89.381 | 3.097 | 860 | 541 | 23 ∶ 9 | 40,98 |
| Verdreht frei | 110.185 | 4.878 | 212.617 | 2.527 | 88.146 | 4.332 | 2.095 | 1.520 | 29 ∶ 2 | 42,04 |
| Ohne Gebühr | 110.675 | 4.457 | 212.548 | 2.941 | 89.906 | 2.572 | 335 | 230 | 19 ∶ 12 | 41,54 |
| GC fest | 110.675 | 4.457 | 212.548 | 2.941 | 89.906 | 2.572 | 335 | 230 | 19 ∶ 12 | 41,54 |
| FK-Liste | 109.916 | 4.257 | 213.507 | 2.941 | 89.947 | 2.531 | 294 | 101 | 20 ∶ 11 | 41,44 |
| Perioden | 110.211 | 4.395 | 213.074 | 2.941 | 89.690 | 2.788 | 551 | 269 | 23 ∶ 9 | 40,95 |
| Bedingt Perioden | 109.869 | 4.301 | 213.510 | 2.941 | 89.724 | 2.754 | 517 | 238 | 22 ∶ 10 | 41,15 |
| FY | 109.698 | 4.305 | 213.677 | 2.941 | 89.537 | 2.941 | 704 | 379 | 22 ∶ 10 | 41,18 |
| Bedingt FY | 109.692 | 4.285 | 213.703 | 2.941 | 89.611 | 2.867 | 630 | 343 | 21 ∶ 10 | 41,25 |
| Kumuliert | 110.640 | 4.361 | 212.679 | 2.941 | 90.255 | 2.223 | −14 | −133 | 18 ∶ 14 | 41,00 |
| Jüngster Abschnitt | 110.108 | 4.386 | 213.186 | 2.941 | 89.623 | 2.855 | 618 | 341 | 21 ∶ 10 | 40,97 |
| Verdreht fest | 110.411 | 4.922 | 212.347 | 2.941 | 87.782 | 4.696 | 2.459 | 1.857 | 30 ∶ 1 | 41,83 |

| Weg | Alt verloren | Selten R · F · O | Ausfälle | Eigenprüfung | Neuunterricht | Geändert | Wirksam | Erstmals | Preis 2 · 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| GC frei | 6.230 | 8.136 · 547 · 34.220 | 224 | 480 | 463 | 494 | 315 | 12,72 | 99.127 · 72.469 |
| Direkt frei | 6.554 | 8.097 · 503 · 34.303 | 273 | 976 | 356 | 473 | 298 | 13,32 | 98.453 · 72.305 |
| Stopp | 6.576 | 8.123 · 564 · 34.216 | 147 | 273 | 327 | 512 | 289 | 13,37 | 98.609 · 70.925 |
| Verdreht frei | 6.037 | 8.140 · 566 · 34.197 | 282 | 273 | 386 | 511 | 350 | 12,82 | 97.902 · 68.634 |
| Ohne Gebühr | 6.129 | 8.156 · 536 · 34.211 | 286 | 687 | 575 | 460 | 347 | 12,75 | 98.820 · 72.078 |
| GC fest | 6.129 | 8.156 · 536 · 34.211 | 286 | 687 | 575 | 460 | 347 | 12,75 | 98.820 · 72.078 |
| FK-Liste | 6.346 | 8.139 · 506 · 34.258 | 289 | 1.125 | 419 | 0 | 0 | — | 98.461 · 72.919 |
| Perioden | 6.208 | 8.105 · 517 · 34.281 | 317 | 1.063 | 438 | 449 | 301 | 12,98 | 98.480 · 72.110 |
| Bedingt Perioden | 6.415 | 8.105 · 499 · 34.299 | 312 | 1.183 | 415 | 260 | 180 | 13,96 | 98.326 · 72.520 |
| FY | 6.551 | 8.085 · 479 · 34.339 | 329 | 1.355 | 368 | 437 | 291 | 13,25 | 98.147 · 72.317 |
| Bedingt FY | 6.512 | 8.099 · 491 · 34.313 | 317 | 1.298 | 385 | 262 | 176 | 14,03 | 98.181 · 72.471 |
| Kumuliert | 5.896 | 8.125 · 522 · 34.256 | 299 | 886 | 471 | 441 | 309 | 12,84 | 98.977 · 72.811 |
| Jüngster Abschnitt | 6.263 | 8.109 · 510 · 34.284 | 315 | 1.093 | 431 | 457 | 305 | 13,17 | 98.395 · 72.079 |
| Verdreht fest | 5.948 | 8.145 · 569 · 34.189 | 319 | 339 | 460 | 507 | 372 | 12,72 | 97.626 · 68.094 |

| Weg | Stabil | Klein | Kurz | Wiederkehrend |
|---|---:|---:|---:|---:|
| GC frei | 25.064 | 23.578 | 23.843 | 17.756 |
| Direkt frei | 24.851 | 23.440 | 23.666 | 17.780 |
| Stopp | 24.710 | 23.361 | 23.633 | 17.677 |
| GC fest | 24.935 | 23.449 | 23.784 | 17.738 |
| FK-Liste | 24.801 | 23.513 | 23.772 | 17.861 |
| FY | 24.752 | 23.404 | 23.588 | 17.793 |
| Kumuliert | 24.874 | 23.680 | 23.851 | 17.850 |

| Kontrolle | Δ fest | Ohne zwei | Siege | Niederlagen |
|---|---:|---:|---:|---:|
| FK-Liste | −41 | −245 | 16 | 16 |
| Perioden | 216 | −77 | 17 | 15 |
| Bedingt Perioden | 182 | −108 | 18 | 14 |
| FY | 369 | 43 | 18 | 14 |
| Bedingt FY | 295 | −16 | 18 | 14 |
| Kumuliert | −349 | −475 | 13 | 19 |
| Jüngster Abschnitt | 283 | −5 | 15 | 17 |
| Verdreht fest | 2.124 | 1.516 | 26 | 6 |

## Zusatzprüfung mit echten alternativen Käufen

[Nachträglicher Vorabplan](PT11GC_POOL_PLAN.md) · [Versuch](../scripts/pool11gc.py) · [Daten](evidence/pt11/choice11gc/pool11gc.json)

Der erste Vergleich bewertet Ersparnisse nach einer gesetzten Gebühr. In der Zusatzprüfung verzichtet eine Aufgabe tatsächlich zugunsten einer anderen auf Lehrkontakte. Frische Starts 784–815. Je acht zufällig gebildete Paare. Beide Fälle behalten ihre Erstkäufe. Erst wenn beide ihren jeweiligen Termin erreichen, werden die verbleibenden Beträge gemeinsam verplant. Die Wahl sieht nur die abgeschlossenen Abschnitte. Sie rechnet für jeden erreichbaren Restbetrag den besten unteilbaren Kauf aus. Die gemeinsame Optimierung vergleicht diese Möglichkeiten über getrennte Arbeitskopien. Bei Gleichstand bevorzugt sie geringere Verschiebungen. Der Optimierer nimmt auch mehr als zwei Aufgaben entgegen. Ungeprüft bleibt die Skalierung auf sehr viele gleichzeitige Fälle.

Alle Wege bezahlen insgesamt 2.979 Einheiten, je Paar exakt gleich viel. Wert ist richtig minus viermal falsch. In der ersten Tabelle vergleichen Δ, Siege und Niederlagen die gemeinsame GC-Wahl mit kumulierter Nachfrage gegen jede Alternative. Die zweite Tabelle stellt jede gemeinsame Wahl ihrer eigenen festen Aufteilung gegenüber. Eine Einheit wird nur einmal als Verschiebung gezählt. Der Zugewinn ist die Summe der positiven Paardifferenzen. „Verlust“ summiert die Beträge der negativen Paardifferenzen. Die Startdifferenzen sind wichtiger als die voneinander abhängigen Paare.

| Weg | Richtig | Falsch | Offen | Wert | Alt verloren | Selten R · F · O | Δ | Ohne zwei | S | N |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| GC gezählt gemeinsam | 115.123 | 4.035 | 208.522 | 98.983 | 4.917 | 8.381 · 589 · 34.230 | — | — | — | — |
| GC gezählt fest | 114.893 | 4.006 | 208.781 | 98.869 | 4.969 | 8.383 · 597 · 34.220 | 114 | −32 | 24 | 8 |
| GC mit FY gemeinsam | 114.776 | 3.885 | 209.019 | 99.236 | 4.918 | 8.401 · 564 · 34.235 | −253 | −298 | 13 | 18 |
| GC mit FY fest | 114.583 | 3.864 | 209.233 | 99.127 | 4.943 | 8.414 · 568 · 34.218 | −144 | −213 | 18 | 14 |
| Direkt gezählt gemeinsam | 114.525 | 3.873 | 209.282 | 99.033 | 4.852 | 8.358 · 585 · 34.257 | −50 | −257 | 17 | 15 |
| Direkt gezählt fest | 114.437 | 3.894 | 209.349 | 98.861 | 4.866 | 8.336 · 586 · 34.278 | 122 | −88 | 22 | 10 |
| Direkt mit FY gemeinsam | 113.647 | 3.596 | 210.437 | 99.263 | 5.200 | 8.311 · 519 · 34.370 | −280 | −477 | 16 | 16 |
| Direkt mit FY fest | 113.707 | 3.665 | 210.308 | 99.047 | 5.165 | 8.310 · 541 · 34.349 | −64 | −299 | 15 | 17 |
| FK-Liste | 113.907 | 3.683 | 210.090 | 99.175 | 5.019 | 8.364 · 538 · 34.298 | −192 | −394 | 18 | 14 |

| Weg | Einheiten | Paare anders | Paare besser | Paare schlechter | Zugewinn | Verlust | Saldo | Ohne zwei | Starts besser | Starts schlechter |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| GC gezählt gemeinsam | 301 | 190 | 101 | 52 | 740 | 626 | 114 | −32 | 24 | 8 |
| GC mit FY gemeinsam | 294 | 191 | 83 | 59 | 598 | 489 | 109 | 36 | 20 | 10 |
| Direkt gezählt gemeinsam | 353 | 199 | 74 | 58 | 549 | 377 | 172 | 98 | 17 | 15 |
| Direkt mit FY gemeinsam | 456 | 224 | 73 | 66 | 570 | 354 | 216 | 103 | 20 | 12 |

**Alle vier Kombinationen gewinnen in der Summe durch gemeinsame Zuteilung.** Der vorab gewählte Hauptweg verschiebt 301 Einheiten in 190 von 256 Paaren. Er gewinnt 24 von 32 Starts, der Vorsprung von 114 kippt ohne die zwei stärksten Vorteile auf −32. Das Vorabziel ist damit verfehlt. Drei weitere Kombinationen bleiben gegenüber ihrer jeweils eigenen festen Aufteilung positiv. Den höchsten Gesamtwert erzielt die frühere direkte Schätzung mit FY-Nachfrage. Diese nachträgliche Rangfolge muss auf frischen Fällen bestätigt werden. In diesem Versuch lernt der Kopf aus früheren eigenen Folgen und nutzt fremde freie Ressourcen innerhalb des gemeinsamen Budgets. Er erfindet die Optimierungsregel nicht selbst.

## Prüfung und Grenzen

[Tests](../tests/test_choice11gc.py) · [Unabhängige Gegenproben](../tests/test_guard11gc.py) · [Befunde](PT11GC_REVIEW.md) · [Änderungsspur](evidence/pt11/choice11gc/trace_gc.py)

Die Gegenproben fanden einen doppelten Angebotsschlüssel, die Wiederverwendung einer veränderlichen Eingabeliste und eine Abrundung der erwarteten Restnutzungen. Die Abrundung änderte vor der Korrektur bei späterem Zufluss 21 Messzeilen für GC frei und je 18 für Direkt frei und Verdreht frei. Jetzt bleibt der Bruchteil erhalten. Die übrigen Vergleiche stimmten schon überein. Alle Tabellen verwenden den neu berechneten Stand. Die Integrationsprobe vergleicht das gemeinsame Budget einschließlich der beiden einzelnen Räte mit den tatsächlichen Einzelverläufen. Der Erstkauf ist in allen Kontrollen gleich. Dass auch er sich lohnt, folgt daraus nicht.

Ein erster Archivprüfer konnte eine noch plausible Änderung der ersten Wirkungszeit oder der Zahl anderer Antworten nicht erkennen. Darum erfasst ein zweiter Ausführungsweg je Entscheidung die veränderten Schlüssel aus den bezahlten Lehrerreaktionen, ohne die Wirkungsrechnung des Hauptlaufs zu benutzen. Die unabhängige Nachrechnung rekonstruiert aus den Startnummern die Nutzung jedes Schlüssels und überprüft damit die erste Abweichung und die Anzahl. Sie löst außerdem die beiden Regressionen jeder Handlung aus den archivierten Summen mit Dezimalarithmetik. Die Prüfer können keine falsche externe Bescheinigung des Hosts ausschließen. Die echte Wartezeit eines Lehrers, offene Sprache und die Wirkung auf eine aktive Population wurden nicht gemessen.
