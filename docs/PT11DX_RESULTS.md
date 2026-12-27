# PT11DX · Was trägt der erste R2-Block zur Rollenwahl bei?

[Versuchsplan](PT11DU_PLAN.md) · [Lokale Referenz DU](PT11DU_RESULTS.md) · [Native Messung](evidence/pt11/roles11du/native.json) · [Neustart ohne R2](evidence/pt11/roles11du/verified.json) · [Prüflauf](https://github.com/Griggelor/VibeWeights/actions/runs/52129847831/job/161193860577)

**Entscheidung.** Der erste R2-Block bleibt optional. DU allein, DU mit R2 und DU mit den bloßen Eingangsvektoren trafen auf beiden Gruppen dieselben Entscheidungen. Alle drei lösten zehn der zwölf ersten und alle zwölf zweiten Berichte. Für den separat gespeicherten Schüler gilt eine stärkere Aussage. Die gewählte Lernvorschrift führt algebraisch zum ursprünglichen DU-Kopf zurück. Sie kann daher keinen zusätzlichen Beitrag des Spenders bewahren.

## Vergleich auf je zwölf Vorlagen

Die [Auswertung](../scripts/native11dx.py) verwendet 48 Lehrvorlagen und je zwölf maskierte Formen aus dem [ersten](../scripts/holdout11du.py) und [zweiten Bericht](../scripts/second11dw.py). Keine Prüfform stimmte nach Maskierung mit einer Lehrform überein. Auch zwischen den beiden Prüfgruppen gab es keine identischen Formen. Die zweiten Berichte beschreiben dieselben geplanten Ereignisse in anderen Formulierungen. Die beiden Gruppen sind daher keine unabhängigen Stichproben aus dem Alltag.

Jede Vorlage geht einmal ein. Die [Merkmalsgewinnung](../scripts/features11dx.py) ersetzt die Namen in Erwähnungsreihenfolge durch Amy, Ben und Clem und das Verb durch „helps“. Damit sieht der Block weder die ursprünglichen Namen und Verben noch die Rollen. Die lokale Entscheidung wurde für alle 864 Originalberichte je Gruppe zurückübersetzt und einzeln gegengeprüft. Die Prüfsumme über die 2.592 rekonstruierten Paarentscheidungen der ersten Gruppe stimmt mit der [DU-Messung](evidence/pt11/roles11du/roles.json) überein. Für R2 wurde je Form nur die normierte Fassung gerechnet.

Die Kosten betragen null bei richtiger Zuordnung beider Rollen, eins bei Enthaltung und fünf bei falscher Zuordnung. Einen Zusatznutzen verlangt der Versuch in beiden Gruppen gegenüber jeder Kontrolle, mit mehr richtigen und höchstens gleich vielen falschen Zuordnungen.

| Verfahren | Erste richtig | Falsch | Offen | Kosten | Zweite richtig | Falsch | Offen | Kosten |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| DU lokal | 10 | 0 | 2 | 2 | 12 | 0 | 0 | 0 |
| **DU mit R2** | **10** | **0** | **2** | **2** | **12** | **0** | **0** | **0** |
| R2 allein | 5 | 0 | 7 | 7 | 6 | 1 | 5 | 10 |
| DU mit Eingangsvektoren | 10 | 0 | 2 | 2 | 12 | 0 | 0 | 0 |
| DU mit Zufallsmerkmalen | 9 | 0 | 3 | 3 | 12 | 0 | 0 | 0 |
| DU mit vertauschten R2-Zeilen im Unterricht | 8 | 2 | 2 | 12 | 11 | 1 | 0 | 5 |
| Lokaler Schüler nach Neustart | 10 | 0 | 2 | 2 | 12 | 0 | 0 | 0 |

**Die Referenz erreicht bereits die Obergrenze des Versuchs.** Zwei erste Berichte unterliegen den gemeinsamen DU-Sperren für „instead of“ und „without“. Die übrigen zehn sowie sämtliche zweiten Berichte löst DU bereits richtig. Bei unveränderten Sperren kann kein Verfahren den verlangten strikten Vorteil erreichen. Die falsch verbundenen Kontextzeilen verursachen zusammen drei Fehlzuordnungen. Das zeigt, dass die Zuordnung der Merkmale das Ergebnis beeinflusst. Einen Gewinn gegenüber DU belegt es nicht. Ein weiterer Vergleich braucht ungelöste, zulässige Fälle, bei denen die Eingaben die entscheidende Information enthalten.

## Rechenweg und Kontrollen

Der erste abgelöste [Cale-R2-Block](../src/vibeweights/front11cy.py) läuft einschließlich der geteilten und gerouteten Experten und des Ausgabemischers in NumPy auf der CPU. Er benötigt keine PLE-Tabelle. Pro Person gehen 2.048 Werte aus dem Mittel der Namenstoken und 2.048 aus dem unmittelbar folgenden Token ein. Am Satzende wird das Namensmittel wiederholt. Der kausale Block kann in dieser Auslese höchstens ein Token über den Namen hinaussehen. Die Eingangsvariante verwendet dieselben Positionen vor dem Block.

Die 393 lokalen Spalten stammen aus den Lehrformen. Jedes Verfahren zentriert die drei Personenzeilen innerhalb ihres Berichts. Ein gemeinsamer Faktor pro Zusatzquelle gleicht die mittlere quadrierte Zeilennorm auf den Lehrdaten an die lokale Norm von 6,83553 an. Kombinierte Merkmale erreichen damit 13,67106. Alle Zusatzquellen haben 4.096 Spalten. Die Zufallskontrolle verwendet einen festen Startwert von 1104. Die Vertauschung verschiebt nur im Unterricht die drei R2-Zeilen jedes Berichts zyklisch um eine Person.

Jedes Verfahren lernt die drei Rollen mit derselben quadratischen Strafe von 2. Die [Zuordnung](../src/vibeweights/triad11du.py) prüft alle sechs Permutationen und verlangt einen Vorsprung über 0,25. Die Sperren bleiben wirksam. Die Messung betrifft die Rollenentscheidung und umfasst keine erneute Schlussprüfung in der Umgebung.

## Weshalb der Schüler exakt zu DU zurückkehrt

Die Untersuchung der identischen Modellprüfsummen ergab nach dem Lauf folgende Erklärung. Es seien $X$ die lokalen Lehrmerkmale, $Z$ die zusätzlichen Kontextmerkmale und $Y$ die zentrierten Rollenziele. Die 48 Lehrformen ergeben 144 Personenzeilen. Mit der Einheitsmatrix $I$ setzen wir

$$
R=(XX^\top+2I)^{-1},
\qquad \alpha=(XX^\top+ZZ^\top+2I)^{-1}Y.
$$

Der gemeinsame Kopf hat lokale Gewichte $X^\top\alpha$ und Kontextgewichte $Z^\top\alpha$. Auf denselben Lehrzeilen ist der Beitrag des Kontextteils damit $ZZ^\top\alpha$. Der Schüler behält die lokalen Gewichte des gemeinsamen Kopfes und lernt zusätzlich, diesen Beitrag aus $X$ mit derselben Strafe vorherzusagen. Daraus folgt

$$
\begin{aligned}
W_{\text{Schüler}}
 &= X^\top\alpha + X^\top RZZ^\top\alpha \\
 &= X^\top R(XX^\top+2I+ZZ^\top)\alpha \\
 &= X^\top RY = W_{\text{DU}} .
\end{aligned}
$$

Die zweite Zeile verwendet $R(XX^\top+2I)=I$. Die Gleichheit gilt in exakter Arithmetik für jedes $Z$, auch bei linear abhängigen Spalten. Gleitkommarechnung und Rundung können im Allgemeinen letzte Stellen verändern. Im gemessenen Lauf stimmten nach Rundung auf zehn Nachkommastellen auch die gespeicherten Modellbytes gemäß SHA-256 überein. Der Schüler belegt 22.924 Byte.

Die [unabhängige Gegenrechnung](../tests/test_identity11dx.py) vergleicht den tatsächlichen Lernpfad mit einer erweiterten Kleinste-Quadrate-Aufgabe für drei Zufallsfälle. Darunter sind rangdefiziente Matrizen und mehr lokale Spalten als Zeilen. Die zweite Prüfung ändert ausschließlich die Strafe der Zusatzregression von 2 auf 4. Für $X=Z=(1,0,-1)^\top$ und die erste Zielspalte $Y_1=X$ ändert sich der erste Schülerkoeffizient von $1/2$ auf $4/9$. Diese Gegenprobe zeigt die Grenze der Identität. Sie belegt keinen Leistungsvorteil einer anderen Strafe. Ob ein anderes Übertragungsverfahren hilft, bleibt offen.

## Ausführung und Nachweis

Der [Arbeitsablauf](../.github/workflows/pt11dx-native.yml) auf [Stand fa98c6e](https://github.com/Griggelor/VibeWeights/commit/fa98c6eee876559ff694d8f35ad408d7236e9893) verwendet Python 3.12 und NumPy 2.3.5 unter Linux mit je einem OpenBLAS- und OpenMP-Thread. Er entfernt die Quelldateien vor der ersten Rechnung und das abgelöste Paket vor den beiden lokalen Prüfungen in frischen Prozessen.

Je nativem Durchlauf wurden 72 Blockaufrufe, 710 Tokenpositionen und 7.623.671.808 Multiplikations- und Additionspaare der gerouteten Experten erfasst. Kein normierter Name und kein normiertes Verb zerfiel in mehrere Token. Eingaben und Blockausgaben haben unterschiedliche Prüfsummen. Die native Wiederholung mit geändertem Hash-Startwert ergab denselben Bericht und dieselben Schülerbytes. Die beiden lokalen Prüfungen reproduzierten alle Schülerentscheidungen ohne Blockaufruf.

| Phase | Sekunden | Maximale Prozessgröße in KiB |
|---|---:|---:|
| Native Messung | 21,084 | 777.116 |
| Native Wiederholung | 21,078 | 776.628 |
| Lokale Prüfung | 0,158 | 48.576 |
| Lokale Wiederholung | 0,144 | 48.416 |

Die Messzeiten der Skriptphasen schließen Download und Abtrennung aus. Der native Lauf umfasst Merkmalsgewinnung, Training und mehrere Kontrollen. Die lokale Prüfung lädt den Schüler und wertet die Prüfgruppen aus. Aus diesen Zeiten lässt sich kein Beschleunigungsfaktor für gleichartige Anfragen ableiten.

| SHA-256 | Wert |
|---|---|
| native.json | `834e6b15353bddb7c1f942da15287478fa0a2eb56135972c8ecea6e1a4ca5427` |
| verified.json | `c4d3ade963ac83d33f61c8c788da63c8cbeff3b3ed59218cd4cc5c23f8ff3e69` |
| DU-Kopf und Schüler | `680d385eff27f0485853cd90574894448a632f8893ca661101cccca5f61f2221` |

## PT11DX2 · Übertragung auf 30 Lehrformen ohne Rollenlösung

[Vorab festgelegtes Verfahren](PT11DX2_PLAN.md) · [Berechnung](../scripts/relay11dx2.py) · [Messbericht](evidence/pt11/roles11du/relay.json) · [Prüflauf](https://github.com/Griggelor/VibeWeights/actions/runs/52130456376/job/161195859158)

**Der Unterricht mit R2 verändert die lokalen Köpfe dauerhaft und verschlechtert die Rollenwahl im Mittel.** Gegenüber dem direkten lokalen Unterricht steigen die Kosten auf den ersten Berichten von 160 auf 187 und auf den zweiten von 63 auf 91. Es kommen in Summe fünf beziehungsweise vier Fehlvorschläge hinzu. Auch die bloßen Eingangsvektoren schneiden in beiden Gruppen nach Kosten günstiger ab als der erste R2-Block. Damit verfehlt DX2 das Ziel. Der Spender bleibt optional.

### Was sich gegenüber DX ändert

Für jeden der 32 Startwerte von 0 bis 31 verwendet DX2 dieselbe zufällige Auswahl von 18 der 48 Lehrformen wie [DV](PT11DV_RESULTS.md). Der Lehrer erhält nur für diese 18 Formen die richtigen Rollen. Er lernt aus lokalen Merkmalen und einer Zusatzquelle. Für die übrigen 30 Lehrformen berechnet er je Person drei kontinuierliche Rollenwerte. Der Schüler lernt allein aus lokalen Merkmalen und gewichtet die 18 bestätigten Lösungen und die 30 Vorhersagen je Form gleich. Die 30 tatsächlichen Lösungen gehen in keine Anpassung ein. Der native Block verarbeitet ausschließlich die 48 Lehrformen. Sämtliche Antworten auf Prüfberichte stammen von lokalen Köpfen.

Damit stammen die zusätzlichen Lernziele von anderen Zeilen als denen, auf denen der Lehrer seine Gewichte geschätzt hat. Die Identität aus DX greift hier für den kombinierten Lehrer nicht mehr. Bei einem rein lokalen Lehrer bleibt die direkte Lösung dagegen optimal. Auf den zusätzlichen Zeilen gibt sie ihre eigenen Zielwerte wieder und fügt dem bisherigen Minimum einen Fehler von null hinzu. Der Lauf prüft diese Gleichheit vor Rundung für jede Auswahl mit absoluter Toleranz von $10^{-12}$. Als Referenz dient der direkt auf 18 Formen gelernte Kopf. Seine Summen für richtige, falsche und offene Antworten sowie die Kosten aller 32 Einzelläufe stimmen auf beiden Listen mit der [DV-Zufallsauswahl](evidence/pt11/roles11du/choice.json) überein.

Die vier kombinierten Lehrer nutzen wahlweise R2, Eingangsvektoren, Zufallsmerkmale oder R2 mit zyklisch verschobenen Personenzeilen auf den 18 bestätigten Formen. Bei der Vorhersage auf den 30 übrigen Formen bleibt die Personenzuordnung unverändert. Die Skalierung der Zusatzmerkmale beruht jeweils auf den 18 ausgewählten Formen. Die quadratische Strafe von 2, der Mindestvorsprung über 0,25 und die Eingangssperren bleiben wie in DX. Erfolg verlangt auf jeder Liste geringere Gesamtkosten und höchstens gleich viele Fehlvorschläge wie jede Kontrolle.

### Ergebnis je 32 Auswahlen und zwölf Berichtsformen

| Unterricht des lokalen Kopfes | Erste richtig | Falsch | Offen | Kosten | Zweite richtig | Falsch | Offen | Kosten |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Nur 18 bestätigte Lösungen | 268 | 11 | 105 | 160 | 341 | 5 | 38 | 63 |
| **Zusätzlich 30 Vorhersagen mit R2** | **261** | **16** | **107** | **187** | **329** | **9** | **46** | **91** |
| Mit Eingangsvektoren | 260 | 14 | 110 | 180 | 330 | 9 | 45 | 90 |
| Mit Zufallsmerkmalen | 238 | 20 | 126 | 226 | 309 | 7 | 68 | 103 |
| Mit vertauschten R2-Zeilen | 240 | 34 | 110 | 280 | 322 | 10 | 52 | 102 |

Auf den ersten Berichten kostete der R2-Schüler bei zwei Auswahlen weniger als der jeweilige direkte lokale Kopf, bei 20 gleich viel und bei zehn mehr. Auf den zweiten Berichten war er einmal günstiger, 21-mal gleich teuer und zehnmal teurer. Gleiche Kosten können verschiedene Einzelentscheidungen verdecken. R2 erzielt geringere Gesamtkosten als die Zufallsmerkmale und die vertauschten Zeilen. Auf der zweiten Liste verursacht R2 jedoch zwei Fehler mehr als die Zufallsmerkmale.

Die 384 Entscheidungen je Verfahren und Liste beruhen auf zwölf wiederholt verwendeten Formen. Beide Listen waren vor DX2 bekannt. Die Wiederholungen zeigen, wie empfindlich die Entscheidung auf die Auswahl des Unterrichts reagiert. Eine blinde Prüfung weiterer Satzstrukturen steht aus. Die Messung trennt auch nicht, welche einzelnen Lehrervorhersagen für spätere Fehler verantwortlich waren.

### Was nach dem Entfernen des Spenders blieb

Der [Arbeitsablauf](../.github/workflows/pt11dx2-relay.yml) auf [Stand d8b46d6](https://github.com/Griggelor/VibeWeights/commit/d8b46d64cae9e78757d511b51c15afe7fc40766c) erfasste je Durchlauf 48 Blockaufrufe, 462 Tokenpositionen und 5.020.188.672 Multiplikations- und Additionspaare der gerouteten Experten. Die Wiederholung prüfte den Messbericht und alle 32 gespeicherten R2-Schüler byteweise. Nach Löschen des abgelösten Blocks lud ein neuer Prozess die 32 lokalen Köpfe anhand ihrer Prüfsummen und reproduzierte auf beiden Listen die Kennzahlen und Prüfsummen der Entscheidungen. Das Laufprotokoll meldet `VWINFO independent reload 32 heads, block calls 0`.

Alle 32 gespeicherten R2-Schüler unterschieden sich jeweils vom direkt trainierten lokalen Kopf. Dasselbe gilt für alle drei Kontrollen mit Zusatzmerkmalen. Veränderte Gewichte und reproduzierbare Entscheidungen belegen die technische Übertragung. Die gemessenen Kosten sprechen gegen den Einsatz dieser Unterrichtsvorschrift für die geprüfte Aufgabe.

SHA-256 von `relay.json` ist `62e1eb772a4683c50e1f0d7ae0c6def55386784ec162ef70b8fd1eb0b7e8c024`.
