# PT11GV · Die seltene Probe verdient ihren Preis nicht zurück

[Vorabplan](PT11GV_PLAN.md) im Stand `1fa25d6d`. 32 neue Starts mit je 32 Abschnitten. Gegenüber derselben Regel ohne gezielte Proben in der seltenen Gruppe kostet die Erkundung **778 Nettopunkte**. Neun Starts gewinnen, 21 verlieren, zwei bleiben gleich. Ohne die zwei höchsten Vorteile fehlen 947 Punkte. Beide Welten ergeben in diesem Vergleich exakt denselben Abstand.

| Gruppe | Proben | Kosten der Proben | Neu richtig / verloren | Nettoabstand zur Abschaltung der seltenen Probe |
| --- | ---: | ---: | ---: | ---: |
| Acht Fragen | 199 | 204 | 365 / 644 | −270 |
| Drei Fragen | 233 | 333 | 214 / 248 | +58 |
| Eine Frage | 250 | 611 | 77 / 144 | −566 |
| Alle | 682 | 1 148 | 656 / 1 036 | −778 |

Die seltene Gruppe verliert 67 richtige Anwendungen, verhindert elf Fehler und zahlt 543 Einheiten mehr. Darin stecken 611 Einheiten gezielte Proben und die Veränderung aller übrigen Käufe. Der Unterschied in den anderen Gruppen zeigt, dass eine umverteilte Ausgabe auch dort Lernmöglichkeiten verschiebt.

## Kontrollvergleich

Die getrennte Regel kommt auf 38 764 Punkte in beiden Welten. Die Tabelle zeigt ihren Abstand zur jeweiligen Kontrolle bei vier Punkten pro Fehler und vollständigem Abzug der tatsächlich ausgegebenen Mittel.

| Kontrolle | Gleichgerichtet | Seltene Quelle umgekehrt |
| --- | ---: | ---: |
| Ohne seltene Probe | −778 | −778 |
| Zufällige Gruppe | −115 | −115 |
| Billigste Gelegenheit | −293 | −293 |
| Ohne gezielte Proben | −946 | −946 |
| Mit GF-Vorwissen ohne Pflichtprobe | −2 757 | −2 241 |
| Gemeinsame Zuverlässigkeit | −1 184 | +892 |
| Getrennt kumuliert | −830 | −830 |
| Nur eigene Auskunft | −946 | −946 |
| Keine Ausgaben | +2 051 | +2 051 |

Der Vergleich mit gemeinsamer Zuverlässigkeit fällt bei umgekehrter seltener Quelle zugunsten der Trennung aus. 19 Siege, 13 Niederlagen und +545 Punkte ohne die besten zwei. Bei gleichgerichteten Quellen gewinnt die gemeinsame Schätzung. Das allgemeine Ziel verfehlt die Regel in beiden Welten.

## Warum Ergebnisse gleich sein können

Für eine neue dritte Quelle werden nur deren GF-Zähler entfernt. Anfangs ist der erwartete Zusatzwert vor Kosten null. Ohne gezielte Anfrage kommt daher auch später kein Beispiel hinzu. Die Kontrolle ohne Proben verhält sich genau wie der ausschließlich eigene Weg.

Bei neutralem Anfang und sauber getrennten Gruppen vertauscht die vollständige Umkehr einer Quelle lediglich die beiden Antwortzeichen in den Erfahrungszählern. Die vorhergesagte Gültigkeit nach der jeweils tatsächlich erhaltenen Antwort bleibt gleich. Das erklärt den identischen Ertrag. Die umgekehrte Welt ist eine Gegenprobe zur gemeinsamen Schätzung und liefert keine unabhängige Bestätigung für die getrennte Regel.

Alle Wege haben dieselben sechs Einheiten. Je Abschnitt wird höchstens eine Drittfrage reserviert, solange weniger als acht Drittanfragen für die Gruppe gebucht sind. Der verbleibende Betrag wird nach dem geschätzten Gewinn verteilt. Die zufällige Kontrolle lost gleichverteilt unter zulässigen Gruppen. Die dritte Quelle fällt mit Wahrscheinlichkeit 0,10 aus, sonst irrt sie mit Wahrscheinlichkeit 0,04 vor der möglichen vollständigen Vorzeichenumkehr. Bei der gemeinsamen Kontrolle bestimmt ein zusätzlicher GR-Stand die Zuverlässigkeit, die Nachfrage wird weiterhin getrennt geschätzt. Die Teilgruppen unterscheiden sich auch in ihren Chancen auf ein günstiges Angebot. Das Experiment identifiziert keinen reinen Effekt der Seltenheit.

## Nachrechnung

[Archiv](evidence/pt11/selection11gp/groups11gv.json), [Nachrechnung](evidence/pt11/selection11gp/verify_gv.py) und Wiederholung mit anderer Hash-Reihenfolge stimmen überein. Jeweils 245 760 Entscheidungen mit allen Gebühren, Ausfällen, Probeplätzen und verwendeten Gedächtnislängen. Aus dem Projektverzeichnis ausführbar.

```sh
d=docs/evidence/pt11/selection11gp
PYTHONPATH=src:scripts python -B -W error scripts/groups11gv.py | cmp - "$d/groups11gv.json"
python -I -B -W error "$d/verify_gv.py"
python -I -B -O -W error "$d/verify_gv.py"
PYTHONPATH=src:scripts:tests python -B -W error -m unittest test_groups11gv
```

[GX](PT11GX_PLAN.md) verwendet dieselben Buchungs- und Lernwege für einen Integritätstest. Er befördert die beschriebene Erkundungsregel nicht zur Standardwahl.
