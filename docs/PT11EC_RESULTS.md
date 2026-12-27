# PT11EC · Wann bezeichnet ein Beruf eine dritte Person?

[Versuchsplan](PT11EB_PLAN.md#ec--eingaben) · [Code](https://github.com/Griggelor/VibeWeights/commit/94427c30aad5d02f9f82d4e97e84d67859045a7f) · [Messdaten](evidence/pt11/selection11eb/intake.json) · [Prüflauf](https://github.com/Griggelor/VibeWeights/actions/runs/52141522473)

**Entscheidung.** Die optionale Eingangsprüfung entscheidet für jede Meldung, wie der Leser einen bekannten Beruf behandelt. Auf 120 gezielten Anfragen traf sie alle erwarteten Entscheidungen. Der bisherige Leser mit durchgehend aktiver Berufsliste verfehlte 48 davon. Auf acht früheren Listen blieben sämtliche Antworten der jeweils von Hand gewählten Konfiguration erhalten, einschließlich der zwölf falschen Paarzuordnungen in DY. Der Versuch stützt den Einsatz im kontrollierten Labor mit vorgegebenem Namensverzeichnis.

## Wer entscheidet über die Rollen?

Der Host stellt Verzeichnis, Berufsliste und angefragtes Paar bereit. Beide angefragten Personen müssen eingetragen sein und im Text vorkommen. Die Anfrage kann das Verzeichnis nicht ergänzen. Weitere Einträge ohne Erwähnung im Text sind zulässig. Die [Eingangsprüfung](../src/vibeweights/intake11ec.py) trifft die folgende programmierte Auswahl.

| Meldung | Entscheidung |
|---|---|
| „With Zoe as the captain and Nina as the cook it is the captain whom Paul salutes“ | Drei bekannte Namen. Die Berufe beschreiben Zoe und Nina. Der Leser darf den Verweis auf „captain“ auflösen. |
| „While the cook is away Paul salutes Zoe“ | Zwei bekannte Namen und ein bekannter Beruf mit Artikel. Die Köchin oder der Koch besetzt den dritten Platz anonym. |
| „Eve is the baker and Jan thanks the baker“ | Zwei bekannte Namen. Der Beruf ist Eve zugeordnet. Die Meldung erfüllt den Auftrag für drei Personen nicht. |
| „Lia and Nina watch while Paul salutes Zoe“ | Vier Namen. Die Meldung wird sowohl mit als auch ohne Eintrag für Lia abgewiesen. |

Bei drei Namen muss jeder Beruf aus der Liste mindestens einmal unmittelbar mit „Name is“ oder „Name as“ zugeordnet sein. Dazwischen darf ein Artikel stehen. Für diese Meldung setzt der Eingang die Berufsliste des [DU-Lesers](../src/vibeweights/triad11du.py) vorübergehend leer. Bei zwei Namen ist genau eine Berufsbezeichnung ohne solche Zuordnung zulässig. Für die Auswahl von Akteur und Adressat bleiben die eingefrorenen Gewichte und die [strenge EA3-Variante](PT11EA_RESULTS.md) zuständig. Ist eine anonyme Person an der Handlung beteiligt, darf der Leser dem angefragten Namenspaar keine Handlung zuschreiben.

## Gezielte Gegenproben

Die [Auswertung](../scripts/check11ec.py) kombiniert zehn Bedingungen mit sechs Namensanordnungen und zwei Verben. Die zwölf Varianten je Bedingung prüfen die Stabilität unter Umbenennung. Sie liefern keine zwölf unabhängigen Satzformen. Beim Vorgänger zählt die Abweichung vom erwarteten Ereignis einschließlich einer erwarteten Enthaltung. Für EC prüft das Skript zusätzlich den Entscheidungsweg.

| Bedingung | Anfragen | Abweichungen vorher | Erwarteter und gemessener Weg in EC |
|---|---:|---:|---|
| Eine angefragte Person fehlt im Verzeichnis | 12 | 12 | ungültig |
| Ein zusätzlicher Eintrag bleibt ungenutzt | 12 | 0 | drei Namen |
| Vierte Person am Satzanfang fehlt im Verzeichnis | 12 | 12 | ungültig |
| Vierte Person ist eingetragen | 12 | 0 | ungültig |
| Unbekannter Anfangsname neben einem Beruf und zwei Namen | 12 | 12 | ungültig |
| Freier Beruf neben drei Namen | 12 | 0 | ungültig |
| Beruf als anonyme dritte Person | 12 | 0 | anonym |
| Berufe als Eigenschaften benannter Personen | 12 | 12 | drei Namen |
| Verneinte Rolle | 12 | 0 | gesperrt |
| Verneinte Handlung | 12 | 0 | gesperrt |

Die fünf [lokal ausgeführten Tests](../tests/test_intake11ec.py) verwenden einen festen, nur von der Reihenfolge abhängigen Rollenkopf. So lässt sich die Eingangswahl getrennt von der Güte der Gewichte prüfen. Bei „With Eve as a pilot Jan thanks someone“ behandelte die erste Fassung den Titel als dritte Person und verwarf erst das angefragte Paar. Nach der Korrektur scheitert die Meldung bereits am Eingang. Weitere Gegenproben betreffen vertauschte Anfragen, wiederholte Namen, mehrere Titel, einen als Beruf eingetragenen Verneinungsausdruck und erzwungene Unsicherheit. Keine dieser Sperren darf einen zweiten Versuch beim älteren Leser auslösen.

## Erhalt früherer Antworten

Für jede der 2.952 vollständig benannten Meldungen verglich das Skript die Ereignisse aller drei Paare einzeln mit EA3 bei manuell geleerter Berufsliste. Alle 8.856 Entscheidungen stimmten überein. „Offen“ zählt eine fehlende Antwort beim richtigen Paar. Eine falsche Zuschreibung an ein anderes Paar kann bei derselben Meldung zusätzlich auftreten.

| Liste | Meldungen | Richtig | Falsches Paar | Offen |
|---|---:|---:|---:|---:|
| DU | 864 | 720 | 0 | 144 |
| DW | 864 | 864 | 0 | 0 |
| DY | 216 | 108 | 12 | 108 |
| DZ | 288 | 264 | 0 | 24 |
| EA | 288 | 288 | 0 | 0 |
| EA-Kontrolle | 144 | 132 | 0 | 12 |
| EA2 | 192 | 144 | 0 | 48 |
| EA2-Kontrolle | 96 | 72 | 0 | 24 |

**Anonymer Beruf.** Die DU-Prüfung ersetzte jeden der drei Namen einzeln durch „the courier“. Bei 720 von 864 Dreiergruppen stimmten alle drei Entscheidungen. 144 erwartete Antworten fehlten, keine falsche kam hinzu. Die Prüfsumme über alle Antworten stimmt mit dem Leser mit aktiver Berufsliste überein.

**Numerische Umgebung.** Die 192 EA2-Meldungen ergaben mit drei Paaren, zwei Regelrichtungen und zwei Fragevorzeichen 2.304 Aufrufe. Es gab 576 richtige Vorschläge, 192 fehlende und keine falschen. Die Prüfsumme der Antworten stimmt mit EA3 überein. Die übrigen sieben Listen wurden hier auf Ereignisebene verglichen.

## Grenzen und Wiederholung

Der Eingang setzt großgeschriebene Namen und die kontrollierte englische Schreibweise voraus. Bestimmte Anfangswörter wie „With“ sind als Satzanfang zugelassen. Kleingeschriebene unbekannte Personen und mehrdeutige Berufsverweise lassen sich damit nicht zuverlässig erkennen. Die Prüfung entscheidet auch nicht über den Wahrheitsgehalt einer Meldung.

„Instead of“ und „without“ bleiben bei den beiden bekannten DU-Formen gesperrt. Die getrennten Proben zur Verneinung einer Rolle und einer Handlung führen beide zur Enthaltung. Die Reichweite der Verneinung bleibt ungeklärt. Auch die vier offenen EA2-Formen bleiben bei 48 Varianten ohne Antwort. Eine Übertragung auf unbekannte Umstellungen ist damit offen.

Der [Arbeitsablauf](../.github/workflows/pt11ec-intake.yml) legt Python 3.12 und NumPy 2.3.5 fest und baut die benötigten Komponenten vor der Messung auf. Nach diesem Aufbau genügt der folgende Aufruf. Der lokale Neustartvergleich bestätigte die Messdatei bytegenau.

```bash
PYTHONPATH=src:scripts python scripts/check11ec.py --out local run
PYTHONPATH=src:scripts PYTHONHASHSEED=122 python scripts/check11ec.py --out local replay
```

SHA-256 von `intake.json` ist `a4a9e526e046874b2bd679ba006c29b781acaa05b61719b4e6546aa12ddc35fc`.
