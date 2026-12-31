# PT11KK · Acht Schulen ohne gemeinsam benutzte Prüfaufgaben

Die [vorab gewählte Aufteilung](PT11KK_PLAN.md) ließ sich ohne Änderung der Ausschlüsse bilden. [Erhebung](https://github.com/Griggelor/VibeWeights/actions/runs/53021568491) · [Festlegung](https://github.com/Griggelor/VibeWeights/commit/080746debdaf2761d008874d9339b7e0525e85f5) · [Quelllauf vor Messung](https://github.com/Griggelor/VibeWeights/actions/runs/53022018362) · [Nachrechnung](https://github.com/Griggelor/VibeWeights/actions/runs/53022722969) · [Inventar](evidence/pt11/lease11kk/kk.json).

## KK.1 bis KK.4 · Was die Daten aussagen

Die [Erhebung](evidence/pt11/lease11kk/survey_kk.py) liest 211.225 Bewertungszeilen in drei GoEmotions-Dateien. 3.882 Zeilen fehlen nach dem Ausschluss unbrauchbarer Verfasser- oder Fadenkennungen. Es bleiben 56.948 verschiedene Kommentar-IDs. Bei der vorläufigen Zählung in Dateireihenfolge bleiben nach eindeutiger Übereinstimmung und einmaliger Aufnahme pro Verfasser und Faden 32.780 Beiträge über 28 Klassen. Diese Zahl dient nur der Planung. Die spätere Auswahl folgt der vorher festgelegten Reihenfolge der Prüfsummen.

Die 16 Klassen der Studie sind eine Teilmenge. Wir untersuchen die Zuordnung zu Kategorien aus der Beschriftung. Die Beurteilungen anderer Menschen sind keine objektive Messung innerer Zustände. Quelle, verwendete Umwandlungen und Attribution von GoEmotions stehen im [Datenplan](PT11KK_PLAN.md). Die Vergleichsbestände aus [JZ](PT11JZ_RESULTS.md) liefern hier ausschließlich Ausschlusskriterien.

## KK.5 bis KK.8 · Ergebnis der Auswahl

Der [Erzeuger](../scripts/schools11kk.py) sperrt zunächst 61.289 frühere unterschiedliche JO-Vektoren. Danach konkurrieren alle Klassen um dieselben Verfasser und Fäden. Ausschlüsse zählen in der Reihenfolge des ersten Grunds, eine volle Klasse wird nicht weiter untersucht.

| Entscheidung | Zahl |
|---|---:|
| Klasse schon voll | 18.511 |
| Verfasser oder Faden bereits vergeben | 436 |
| Exakt gleicher Merkmalsvektor | 63 |
| Zu ähnliche Wortmenge | 13 |
| In eine der acht Schulen aufgenommen | 5.888 |

Die 5.888 Aufnahmen stammen aus 5.888 Verfasserkennungen und 5.888 Fäden. Je Schule 16 Klassen mit jeweils 36 Lehr- und zehn zurückgehaltenen Beispielen, insgesamt 4.608 und 1.280. Die 4.608 Lehrbeispiele zerfallen in 1.280 Geberbeispiele, 256 örtliche Startbeispiele und 3.072 neue, erst nach der Antwort aufgelöste Lektionseingaben. Innerhalb einer Schule teilen sich die beiden Seiten die Rolle des fremden Gebers. Die Schule bleibt die Vergleichseinheit.

Die [unabhängige Prüfung](evidence/pt11/lease11kk/verify_kk.py) verwendet eine andere Einlese- und Suchmethode. Sie reproduziert die beiden vollständigen Matrizen einschließlich Reihenfolge und Datentyp und prüft das Inventar ab den neun gebundenen Originalen. Zusätzlich [künstliche Quellen](../tests/test_verify11kk.py) und [Grenzfälle](../tests/test_window11kl.py) einschließlich Jaccard genau 4/5, konkurrierender Autoren, widersprüchlicher Stimmen und Vergleich mit erschöpfender Suche. Die neun Originale liefen im temporären Arbeitsverzeichnis des GitHub-Prüfrechners. Die lokalen Prüfungen der neuen Aufteilung verwendeten synthetische Eingaben. Im Projekt verbleiben keine Originalkommentare, Kennungen oder Unterrichtsmatrizen dieser Untersuchung.

Verschiedene Kennungen garantieren keine verschiedenen natürlichen Personen. Die früheren Datensätze erlauben keinen Abgleich aller Kennungen. Sinngleiche Umformulierungen mit wenig Wortüberschneidung bleiben möglich. Der zweite Durchgang [KS](PT11KS_PLAN.md) erhält alle Ausschlüsse aus KK. Seine Ergebnisse sind getrennt zu bewerten.
