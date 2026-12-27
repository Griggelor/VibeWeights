# PT11EE · Was eine dritte Beobachtung gegen gemeinsame Falschmeldungen leistet

[Geprüfter Code](https://github.com/Griggelor/VibeWeights/commit/d8a7bd343107e6a3358c124babc9ba5e11c04b53) · [Messdaten](evidence/pt11/selection11eb/observed.json) · [Versuchsplan](PT11EB_PLAN.md) · [Ausgangsversuch DW](PT11DW_RESULTS.md) · [Prüflauf](https://github.com/Griggelor/VibeWeights/actions/runs/52141845165/job/161232395918)

**Eine korrekte externe Beobachtung verhinderte alle zehn falschen Bestätigungen.** Lieferte die externe Quelle denselben Fehler wie die beiden Berichte, kehrten alle zehn zurück. Der Vergleich kann Widersprüche erkennen. Ob die dritte Quelle die Wahrheit sagt, bleibt offen.

## Ergebnis

| Berichte | Vergleich mit der simulierten Beobachtung | Fälle | Vollständig richtig | Falsche Bestätigung | Ganz offen |
|---|---|---:|---:|---:|---:|
| Unverändert | Ausgeschaltet | 864 | 720 | 0 | 144 |
| Unverändert | Richtige Referenz | 864 | 720 | 0 | 144 |
| Beide nennen die falsche Zielperson | Ausgeschaltet | 12 | 0 | 10 | 2 |
| Beide nennen die falsche Zielperson | Richtige Referenz | 12 | 0 | 0 | 12 |
| Beide nennen die falsche Zielperson | Derselbe Fehler wie in beiden Berichten | 12 | 0 | 10 | 2 |

Ein vollständiger Fall verlangt einen richtigen Vorschlag für das tatsächliche Ereignis und Enthaltung bei beiden anderen Personenpaaren. Die Zusatzprüfung darf nur Vorschläge sperren. Sie konnte deshalb weder die richtige Zielperson aus eigener Kraft einsetzen noch die 144 offenen Fälle lösen.

Die 864 Fälle kombinieren zwölf Formpaare mit zwölf Verben und sechs Namensreihenfolgen. Für die Fehlerkontrollen standen vorab die ersten zwölf Fälle fest, also alle Formen mit einem Verb und einer Namensreihenfolge. In beiden Berichten wurden die Namen der Zielperson und der unbeteiligten Person getauscht. Die Berichte erhielten neue gültige Zuordnungen. Die Fragen und die tatsächliche Referenz blieben gleich. Die zwölf Varianten erlauben keine Schätzung einer allgemeinen Fehlerrate.

## Was gerechnet wurde und was vorausgesetzt ist

**Tatsächlich gerechnet.** Derselbe eingefrorene DU-Kontextkopf las beide Berichte getrennt. Die numerische Umgebung führte insgesamt 5.940 Anfragen aus, einschließlich der Gegenproben. Das bestehende `PairGate` prüfte die beiden Berichte. Bei eingeschaltetem `ObservationGate` verglich der Ereignisexperte die übereinstimmende Lesart zusätzlich mit dem aktuellen strukturierten Eintrag aus handelnder Person, Verb und Zielperson. Alle Ergebnisse blieben Vorschläge. Ohne Validator entstanden keine neuen Fakten.

**Simuliert.** Das Prüfskript lieferte die dritte Beobachtung direkt aus der Aufgabenannotation oder aus einer gezielt verfälschten Variante. Es gab keinen realen Sensor und keinen dritten Lesedurchlauf zur Ermittlung der Wahrheit. Die korrekte Beobachtung setzt die richtige Antwort bereits voraus. Der Versuch misst den Nutzen und die Grenze des Vergleichs bei vorgegebener Referenz.

**Vertrauensgrenze.** Der Host legt Welt, Vorgang, Quellenidentitäten, vollständige Herkunft und den aktuellen Prüfwert des gespeicherten Zustands fest. Die Prüfung verlangt eine eigene Quelle und getrennte Ursprünge gegenüber beiden Berichten. Eine verdeckte gemeinsame Ursache oder falsche Herkunftsangaben kann sie damit nicht erkennen.

## Gegenproben und Wiederholung

- Eine gemeinsame Herkunft der Berichte oder eine Überschneidung der dritten Quelle mit jeweils einer Berichtsquelle sperrte alle zwölf Fälle. Ebenso wirkten ein anderer Vorgang, vertauschte Richtung, ein anderes Verb und eine zusätzliche Handlung.
- Nach einer widersprechenden Revision blieb die Sperre auch nach einer richtigen Meldung zu einem anderen Vorgang bestehen. Nach Korrektur waren wieder zehn der zwölf Fälle vollständig. Ein Widerruf sperrte alle zwölf, die Wiederaufnahme stellte die zehn wieder her. Gespeicherte aktive und widerrufene Zustände blieben nach dem Laden wirksam.
- Vier zusätzliche Tests prüften unter anderem Welt und Quellenidentität, veraltete Revisionen, beschädigte oder falsch strukturierte Dateien, das erneute Einspielen eines alten Zustands gegen den aktuellen Prüfwert und unabhängigen Unterricht zu einem anderen Verbpaar. Alle vier bestanden.

Mit den vorbereiteten DU-Artefakten im Ausgabeverzeichnis erzeugt `run` die Datei einmalig. Für eine vorhandene Messdatei genügt `replay`.

```bash
PYTHONPATH=src python scripts/inspect11ee.py --out ../eb run
PYTHONPATH=src python scripts/inspect11ee.py --out ../eb replay
PYTHONPATH=src python -m unittest discover -s tests -p test_observe11ee.py
```

Der zweite Prozess reproduzierte die Messdatei bytegleich. SHA-256 von `observed.json` ist `872a2926cbf001afd7bc107ca9cf916d868632f37454b812dd5cad565ed51ebb`.

Der Projektauftrag verlangte die Trennung von Übereinstimmung und unabhängiger Beobachtung. ChatGPT implementierte die optionale Prüfung und den Versuchsaufbau. Der Versuch belegt keine neu erlernte Fähigkeit zur Wahrheitsprüfung und ändert die aktive Population nicht.
