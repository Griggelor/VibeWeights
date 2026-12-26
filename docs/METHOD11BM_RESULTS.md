# PT11BM · Was sechs Zahlen über das Fragen verraten

[Vorabplan](METHOD11BM_PLAN.md) · [Versuch](../scripts/method11bm.py) · [Tests](../tests/test_method11bm.py)

**Neue Schüler sparten unter stabilen Bedingungen 48 Auskünfte gegenüber dem neutralen Start.** Eine feste Teilung des Warenwerts brauchte nochmals 43 weniger. Bei einer Umkehr der Regel kostete das Erbe 56 zusätzliche Auskünfte, bei schnellem Wechsel sogar 149. Damit ist der vorab geforderte Hinweis auf Einfluss und Nutzen im passenden Umfeld erreicht. Der praktische Vorteil gegenüber der einfachen Referenz fehlt.

## Welches Wissen kam an?

32 Spender bearbeiteten jeweils 192 synthetische Fahrten, zusammen 6.144 Fälle mit 8.022 angeforderten Auskünften. Diese Vorarbeit kommt zum Aufwand der Schüler hinzu. Die sechs Zahlen sind Wahrscheinlichkeitsgewichte für drei globale und drei nach einem sichtbaren Wert geteilte Zähler. Die Vergessensfaktoren lauten jeweils 1, 0,94 und 0,72. Im Mittel kamen 6,23 %, 2,78 %, 1,67 % sowie 78,01 %, 9,64 %, 1,67 % an. Das gelernte Verfahren bevorzugte eine Unterteilung mit langem Gedächtnis. Die Arten der Zähler, das Vorschlagen neuer Trennwerte und die Aktualisierungsformel waren vorgegeben.

Pro Linie startete ein isolierter Python-Prozess mit leerem Lernzustand. Seine temporäre Umgebung enthielt die notwendigen Quellmodule und den Versandversuch ohne Fahrten-Generator. Die laufende Nummer bestimmte die neuen Zufallsfolgen. Einzig die sechs Gewichte gingen als Lernzustand über die Standardeingabe ein. Nach den Importen blockierte ein Audithook weitere Dateiöffnungen, Importe, Netzwerk- und Prozessaufrufe. Das prüft den benutzten Pfad, ohne eine Betriebssystem-Sandbox zu ersetzen. Jeder Schüler und jede Bedingung startete mit leeren Zählern. Die ersten beiden Entscheidungen stimmten vor dem ersten möglichen neuen Schnitt bei allen drei Adaptive-Varianten überein.

Die Umgebung kennt die vollständige Aufgabe. Die Wahl erhält nur Warenwert, Feldnamen und einen eigenen Zufallsgenerator. Der Schüler sieht als Rückmeldung nur, ob die gewählte Frage den Fall abschloss. Die Kosten sind eine Auskunft bei Abschluss, sonst zwei. Der zweite Schritt ist dann zwingend. Für 76 Stichproben mit übernommener Methode liefen der schnelle Pfad und der reale strukturierte Dialog nebeneinander. Wahl, Anzahl der Auskünfte, Lernzustand und Ergebniszahl stimmten in allen Fällen mit den Erwartungen überein. Außerhalb der Stichprobe wurden die notwendigen Rückfragen aus den Aufgabendaten ermittelt. Es gibt keinen durchgängigen Sprachtest aller Fälle.

## Vergleich auf je 3.072 frischen Versandaufgaben

Jede Spalte verwendet für alle Verfahren dieselben Aufgaben. Die Werte zählen alle Auskünfte. Ein Verfahren ohne Wahlvorteil braucht im Erwartungswert 1,575 je Fall. Die stärkste einfache Variante je Spalte ist nachträglich aus den fünf vorab festgelegten Verfahren gewählt. Die feste Halbierung liegt in der Lücke zwischen den niedrigen und hohen Warenwerten und trifft damit die simulierte Teilung.

| Verfahren | Stabil | Umkehr nach 48 | Wechsel alle 12 | Zufall |
|---|---:|---:|---:|---:|
| Neutral | 4.080 | 4.328 | 4.554 | 4.823 |
| Sechs gelernte Gewichte | 4.032 | 4.384 | 4.703 | **4.814** |
| Globale und geteilte Gewichte vertauscht | 4.198 | 4.486 | 4.707 | 4.847 |
| Global kumulativ | 4.861 | 4.874 | 4.843 | 4.838 |
| Global mit 0,85 | 4.799 | 4.857 | **4.541** | **4.814** |
| Halbiert kumulativ | **3.989** | 4.779 | 4.807 | 4.841 |
| Halbiert mit 0,85 | 4.000 | **4.122** | 4.739 | 4.843 |
| Je genauem Wert kumulativ | 4.038 | 4.805 | 4.825 | 4.821 |

Gepaarte Ersparnis gegenüber neutral pro 96 Fälle. Die 95-%-Intervalle beziehen sich auf die 32 unabhängigen Zufallsfolgen innerhalb dieser Simulation. Nur die erste Zeile prüft die primäre Hypothese. Bei anderen Aufgabenverteilungen können sich die Verhältnisse ändern.

| Bedingung | Mittel | 95-%-Intervall | Siege / gleich / Niederlagen | Andere Fragen | Zweitfragen gespart / zusätzlich |
|---|---:|---:|---:|---:|---:|
| Stabil | +1,50 | +0,81 bis +2,19 | 23 / 7 / 2 | 108 | 65 / 17 |
| Umkehr | −1,75 | −2,69 bis −0,81 | 6 / 4 / 22 | 288 | 96 / 152 |
| Periodisch | −4,66 | −5,87 bis −3,45 | 1 / 3 / 28 | 612 | 186 / 335 |
| Zufall | +0,28 | −1,04 bis +1,60 | 16 / 4 / 12 | 578 | 251 / 242 |

Bei stabiler Teilung entstanden 38 der 48 eingesparten Auskünfte auf den ersten 24 Aufgaben je Linie und 47 auf den ersten 48. Bei der Umkehr sparte die Übertragung in der ersten Hälfte 56, in der zweiten kostete sie 112 zusätzliche Auskünfte. Bei Zufall änderte sie oft die Wahl, ohne verlässliche Verbesserung.

## Nachträgliche Ursachenprüfung

Drei weitere Eingriffe liefen nach der vorab geplanten Auswertung. Der erneute Lauf reproduzierte sämtliche ursprünglichen Einzelwerte. „Nur Teilung“ erhält die gelernte Gesamtmasse für geteilte und globale Zähler und verteilt sie gleich auf die drei Zeitskalen. „Nur Zeitskala“ erhält die Massen der drei Faktoren und halbiert sie jeweils zwischen global und geteilt. Die feste Präferenz verteilt 90 % auf geteilte kumulative Zähler und die übrigen 10 % gleich auf alle sechs Positionen.

| Eingriff | Stabil | Umkehr | Periodisch | Zufall |
|---|---:|---:|---:|---:|
| Nur Teilung | 4.033 | 4.269 | 4.574 | 4.821 |
| Nur Zeitskala | 4.067 | 4.419 | 4.695 | 4.829 |
| Feste Präferenz ohne Spender | 4.028 | 4.427 | 4.722 | 4.819 |

Beim Wechsel schadet vor allem das übernommene lange Gedächtnis. Die Präferenz für Teilung allein erhält im stabilen Fall fast den gesamten Vorsprung. Auch eine feste, zur Übungswelt passende Präferenz erreicht ihn. Der Versuch zeigt daher keinen Bedarf für individuelle Vererbung. Der nächste eigenständige Test sollte die übernommene Strukturpräferenz von der lokal neu gewählten Zeitskala trennen, auch bei unbekannten Grenzen und anders verteilten Eingaben. Keine automatische Übernahme als Standard.

## Reproduktion

```sh
export PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1
python scripts/method11bm.py
python -m unittest discover -s tests -p test_method11bm.py
```

Der Lauf erzeugt `tmp/bm/method.json` mit den 32 Einzelreihen und Zusammenfassungen. Python 3.12.16, Standardbibliothek, Basis 27ab5359 mit dem im Plan benannten Adaptive-Stand. Erster Lauf 6,78 s, erneuter Lauf einschließlich Zusatzkontrollen und Vergleich der Ausgangswerte 10,26 s. Vier Tests in 0,48 s bestanden, ohne Überspringen, Warnung oder Abbruch. Vorabplan SHA-256 `b272f5ce8ee5ada36dd29a000416c6fbb89f47378b2f92899cd755d6ed1eaba8`. Rohdaten SHA-256 mit LF `ffd0913366f6bd3ad01b5b3848613964eca30ca91fecce3e3a8ad92b2c157f1f`.
