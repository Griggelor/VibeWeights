# PT11FB · Sprachliche Rückfragen aus offenen Meldungen

[Vorabplan](PT11FB_PLAN.md) · [Fragebildung](../src/vibeweights/inquiry11fb.py) · [Messung](../scripts/inquiry11fb.py) · [Tests](../tests/test_inquiry11fb.py)

**Ergebnis.** Die adaptive Wahl gewinnt im engen Versuch bei gleicher Zahl von Lehrantworten in jedem der acht gepaarten Starts gegen beide Kontrollen. Sie gibt 229 von 640 möglichen Rollen richtig zurück. Die 411 übrigen bleiben offen. Bei vollständig fremden Begriffen bestehen falsche Zusagen fort. Keine Aktivierung. Die frühere Auswertung mit den ursprünglichen EW2-Belegen ergibt erneut 48 richtige Rollen, 48 verlorene, 16 falsche Zusagen und 160 richtige Enthaltungen auf 272 Fällen. Die neuen Zahlen stammen aus einem eigenen Versuch.

## Was selbst gewählt wurde

Die KI-Versuchsleitung legte die Grammatik, die beiden Lehrkontexte, simulierte Quellen und Urteile sowie das Budget fest. Auf jeder der acht EW-Kopien startet die EW2-Zurückstellung ohne zusätzliche Belege. Der Lernende sammelt Gegenstände und Handlungen aus tatsächlich zurückgestellten kurzen Meldungen, kreuzt sie und entfernt bekannte, gesperrte oder nicht in beiden Kontexten offene Vorschläge. Aus einer EW-Sperre bildet er jeweils eine Gegenfrage, etwa ob bei „ofen probe verlegt“ gegenüber „ofen probe vertagt“ eine Rolle zulässig ist. Er wiederholt den Kontrast bei einer zweiten Quelle mit „ton“. Erst zwei passende positive Belege erlauben die Freigabe über EW2.

Je Zweig und Start sechs Fragenpaare. Jede der 25 Beziehungen hat vorab zufällig null bis vier Nutzungen. Häufigkeit wählt den häufigsten offenen Fall, Zufall zieht ohne Zurücklegen. Die adaptive Regel multipliziert die um eins erhöhte Nachfrage mit dem geglätteten bisherigen Anteil doppelter Freigaben zur gleichen Handlung, also (Freigaben + 1) / (Versuche + 2). Widerspruch zählt als erfolgloser Versuch. Die Wahl erhält keine Prüfungstexte oder Sollwerte. Anschließend prüft ein enger Leser die neue Folge Handlung, Gegenstand, langes Kontextwort. Er verlangt dieselbe EW-Antwort und eine bestätigte kanonische Form in dieser Welt.

## Messung

Jede Zeile umfasst 64 Durchgänge mit je 25 Beziehungen und zusammen 768 Lehrantworten. Die Spanne bezeichnet richtige Rollen je Start über alle acht Zweige. Die Zahl neuer Lehrbelegbytes enthält die EW2-Hülle. Sie ist kein Maß für die reale Lehrzeit.

| Urteil | Wahl | Richtig | Verloren | Falsch | Enthaltung richtig | Spanne | Belegbytes |
|---|---|---:|---:|---:|---:|---:|---:|
| Normal | Adaptiv | 229 | 411 | 0 | 960 | 24–30 | 38.150 |
| Normal | Häufigkeit | 155 | 485 | 0 | 960 | 13–24 | 38.521 |
| Normal | Zufall | 156 | 484 | 0 | 960 | 16–21 | 38.467 |
| Invertiert | Adaptiv | 276 | 620 | 0 | 704 | 31–37 | 38.446 |
| Invertiert | Häufigkeit | 214 | 682 | 0 | 704 | 22–32 | 38.403 |
| Invertiert | Zufall | 211 | 685 | 0 | 704 | 24–30 | 38.357 |

Normal erlauben „verlegt“ und „bestanden“ sowie „kontrolle verschoben“ eine Rolle. Die Gegenwelt kehrt die Wertung um. „inspektion verschoben“ bleibt in beiden Fällen widersprüchlich. Beide Welten begünstigen die Ähnlichkeit nach Handlung. Inversion widerlegt eine feste Vorliebe für bestimmte Wörter, prüft aber keine beliebigen Bedeutungswechsel. Die adaptive Wahl nutzt in beiden Läufen ausschließlich bereits beobachtete Beziehungen. Nur Zufall wählt je 63 völlig neu kombinierte Beziehungen. Das Erzeugen der Kontraste hat damit keinen gesondert nachgewiesenen Vorteil gegenüber einer Auswahl aus beobachteten Paaren.

- In kanonischer Form gelingen jeweils gleich viele Rollen. Ohne die zusätzliche Umstellung oder nach Entzug der Belege gelingen in der neuen Reihenfolge null. „bestanden“ ist neu gegenüber EW, kommt aber in der Nutzung vor. Im Normalfall gelingen damit 134, 84 und 74 von 320 möglichen Antworten.
- Bei vier vollständig zurückgehaltenen Wortvarianten je Durchgang ergeben sich pro Arm 64 richtige, 64 verlorene, 64 falsche und 64 korrekt zurückgestellte Fälle. Wo beide Wörter fremd sind, lässt EW2 die bestehende Rolle durch.
- Die dritte, dem Router bekannte Welt erhielt für diese Beziehungen keinen Unterricht. Dieselben Texte wurden alternativ als stabil oder verändert gewertet. Die Zurückstellung schützt alle 640 bzw. 896 geänderten Fälle und verliert ebenso viele stabile Antworten. Der Leser erkennt den Wechsel nicht.
- Alle 31 alten EW-Entscheidungen je Durchgang blieben einschließlich Grund, Welt und Kopf erhalten. Ein eigener Test zeigt, dass derselbe falsche Bescheid unter zwei Kennungen die Freigabe auslösen kann. Keine menschliche Prüfung oder allgemeine Sprachleistung. Als Nächstes wäre eine Verteilung mit gegenläufigen Bedeutungen derselben Handlung zu prüfen.

## Nachbau und Grenzen der Wiederaufnahme

Ausgang 456d433d, Linux, Python 3.12.16. Der erste Import wartete auf lokal noch fehlende Module. Danach bestanden sechs EW2-Tests vor der Umsetzung. Der erste Vollversuch mit gleich initialisierten Zufallsströmen ergab normal 226/144/141 und invertiert 279/224/224. Zur Trennung von Nachfrage und Stichentscheid erhielt der zweite Generator eine eigene Startkennung. Die Tabelle zeigt den erneuten Lauf. Jeder abgetrennte Interpreter erhielt nur Belege, Prüfsummen, Kontext und Fragen. Der Test vergleicht Entscheidung und Weg sowie den vollständigen Entzug zurück zur EW2-Zurückstellung. Er speichert keine laufende Auswahl zwischen zwei Lehrfragen.

```sh
export PYTHONPATH=src:scripts PYTHONDONTWRITEBYTECODE=1
python -B -W error -m unittest tests.test_inquiry11fb tests.test_contrast11ew2 tests.test_binding11ew tests.test_retention11eq3
PYTHONHASHSEED=3 python -B scripts/inquiry11fb.py | sha256sum
PYTHONHASHSEED=109 python -B scripts/inquiry11fb.py | sha256sum
```

29 Tests einschließlich sieben neuer Tests in 9,071 Sekunden bestanden, keine Auslassungen, Warnungen oder Abbrüche.
Die Vollmessungen dauerten lokal 37,149 und 20,339 Sekunden. Beide JSON-Berichte einschließlich Zeilenumbruch waren bytegleich, SHA-256 `c0e3befe25fdeec62a55c66e1a0aeb76273ab9410a2ee1c70f2dc8b2ece4a876`.
