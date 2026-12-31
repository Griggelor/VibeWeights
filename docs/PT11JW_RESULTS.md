# PT11JW · Wann eine ganze Quelle ausscheiden sollte

[Diagnoseplan](PT11JW_PLAN.md) · [Regel](../src/vibeweights/source11jw.py) · [Versuch](../scripts/guard11jw.py) · [Archiv](evidence/pt11/transfer11ji/jw.json) · [Nachrechnung](evidence/pt11/transfer11ji/verify_jw.py) · [Grenzfälle](../tests/test_source11jw.py)

**Nachträgliche Diagnose mit denselben Prüfanfragen wie JU.** Eine Grenze für die gesamte Quelle kann die Verluste durch vollständig fremde Beiträge in diesen Schulen beseitigen. Bei nur einem Zehntel geteilter Anliegen ist die adaptive Regel weiterhin zu großzügig. Die einfache Viertelregel lässt dann auch alle richtigen Beiträge ungenutzt. Kein Grund für eine automatische Aufnahme unbekannter Geber in JV.

## JW.1–5 · Zweite Entscheidung

[JU](PT11JU_RESULTS.md) entscheidet für jede Zeile einzeln. Für die Quellprüfung wird aus denselben zwei lokalen Hälften der Anteil p stärkster falscher Paarungen oberhalb der jeweiligen JU-Schwelle gemessen. Die adaptive Variante übernimmt eine Quelle, wenn der Anteil der ausgewählten Zeilen über p plus zweimal der Quadratwurzel aus p(1−p) geteilt durch die Platzzahl liegt. Die Umsetzung rechnet nach Vorzeichenprüfung und Quadrieren exakt mit Ganzzahlen. Abhängige Paarungen erlauben keine Interpretation als statistischen Test.

Die Kontrolle verlangt mindestens ein Viertel angenommene Zeilen bezogen auf alle Plätze. Ergänzend nach dem Plan eine Diagnose mit einem Viertel der tatsächlich nicht leeren Plätze. Der Empfänger bezahlt in allen Fällen die bereits eingegangenen Pakete. Die Quelle mit nur einem gemeinsamen Anliegen und die mit einem Zehntel verwenden dieselben Permutationen wie JU. Abweichende Beiträge kommen aus der anderen Sammlung, danach folgen gegebenenfalls leere Plätze. Bei CLINC und 15 echten Beiträgen sind 77 fremde und 58 leere Plätze vorhanden. Bei Banking und sieben echten Beiträgen sind es 70 fremde ohne Leerstellen.

## JW.6–8 · Gewinne und Schäden

| Bestand | Geteilte Anliegen je Quelle | Nur JU | Adaptiv | Viertel aller Plätze | Viertel belegter Plätze | Wahre Zuordnung |
|---|---:|---:|---:|---:|---:|---:|
| Banking77 | 77 | 1.661 | 1.661 | 1.661 | 1.661 | 1.674 |
| Banking77 | 39 | 1.587 | 1.587 | 1.587 | 1.587 | 1.612 |
| Banking77 | 7 | 1.496 | 1.501 | 1.519 | 1.519 | 1.544 |
| Banking77 | 1 | 1.486 | 1.519 | 1.519 | 1.519 | 1.521 |
| Banking77 | 0 | 1.485 | 1.519 | 1.519 | 1.519 | 1.519 |
| CLINC150 | 150 | 2.741 | 2.741 | 2.741 | 2.741 | 2.764 |
| CLINC150 | 75 | 2.683 | 2.683 | 2.683 | 2.683 | 2.703 |
| CLINC150 | 15 | 2.623 | 2.623 | 2.666 | 2.621 | 2.667 |
| CLINC150 | 1 | 2.618 | 2.666 | 2.666 | 2.666 | 2.666 |
| CLINC150 | 0 | 2.618 | 2.666 | 2.666 | 2.666 | 2.666 |

Referenzen rein lokal 1.519 von 2.200 bzw. 2.666 von 3.460 Anwendungen. Beim Zehntel akzeptiert die adaptive Regel bei Banking drei der acht Quellen, darin 20 richtige von 43 Zeilen. Bei CLINC alle acht Quellen und 114 richtige von 193 Zeilen. Es fehlen 18 bzw. 43 Treffer gegenüber lokal. Eine Regel auf Grundlage der belegten Plätze allein nimmt bei CLINC sieben Quellen an und kostet 45 Treffer. Eine pauschal strenge Grenze würde beispielsweise bei einer einzelnen passenden Zeile mit ansonsten leeren Plätzen auch einen brauchbaren Spezialisten aussortieren.

Die [Auswertung](evidence/pt11/transfer11ji/report_js.py) trennt jede Lage. Die Nachrechnung bestätigt alle 24 wiederverwendeten JU-Fälle, die acht Schulen und 40 Verläufe in 69,960 s. 15 echte Archivveränderungen erkannt. Die Messläufe mit und ohne optimierten Interpreter waren in 85,826 und 102,413 s bytegleich. Die unabhängige Prüfung der Zähler umfasste 57.541 adaptive und 29.114 feste Entscheidungen. Bei 150 Plätzen, 102 Treffern und 180 falschen Vergleichstreffern unter 300 ist die adaptive Grenze exakt erreicht. Gleichstand bedeutet Ablehnung. Eine Gleitkommarechnung kann hier falsch annehmen.
