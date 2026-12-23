# PT11BA · Welche Fähigkeiten bleiben nach Abschalten der Spender?

23. Dezember 2026 · [Vorhaben und Nachtrag](PT11BA_PLAN.md) · [Nachbau und Prüfungen](COURSE11BA.md) · [Entscheidungsprotokolle](evidence/pt11/assimilation11ba/decisions.json) · [Lernstand](evidence/pt11/assimilation11ba/protected.json)

**Der Schüler hat in vier Versuchen jeweils acht von zwölf Rechenfunktionen selbst ausgewählt und aus Gewichten übernommen.** Im ersten gespeicherten Stand löst er nach dem Neustart 25 von 48 Physikfragen einschließlich Sprachzugang und Rechnung. 32 der 48 Fragen betreffen tatsächlich übernommene Funktionen. Der Rest scheitert an fehlenden Fähigkeiten oder an der Zuordnung. Es gibt noch keinen Befund zu freier Diskussion, Herleitung oder allgemeinem Expertenwissen.

## Was bedeutet hier selbst entscheiden?

Die Redaktion bestimmt die verfügbaren Lerngelegenheiten, die Schnittstellen, das Budget und die Prüfregeln. Der Schüler sieht weder die abschließenden Prüftexte noch deren Ergebnisse. Sein Sprachlerner wählt während des Unterrichts wiederholt Frage und Spender. Der numerische Teil entscheidet anhand eigener Fehler, welche Aufgaben er angeht und welches Netz er übernehmen kann. Die Reihenfolge folgt aus den Messungen. Es gibt keine fest eingebaute Bevorzugung von CHSH oder eines bestimmten Spendernamens. Die beiden Budgets sind getrennt. Es handelt sich um einen neuen Assimilator für den vorhandenen Schüler, nicht um selbst erfundene Physik oder selbstständige Recherche.

**Ausgangslage.** Schüler 16521, frei, Schritt 8192 aus PT11AY. Die 300 deutschen Einträge und ihre 38 Wege stimmen mit dem geladenen Elternstand in allen 300 Fällen überein. Für die neuen Experimente kamen 36 deutsche Beschreibungen für zwölf physikalische Fragestellungen hinzu. Die neue Wortmerkmalsmatrix kennt auch Einzelbuchstaben wie X und Y. Die lokale Ausgangslinie in dieser Runde ist daher stärker als die ursprüngliche Wortsuche. Die vier Seeds 11641 bis 11644 variieren Unterricht und Netze beim selben Elternstand. Sie sind keine vier unabhängigen Populationen.

**Spenderfreiheit.** Bei jeder Hauptmessung erhält ein Prozess mit Python im isolierten Modus lediglich [die kleine Inferenzdatei](../src/vibeweights/child11ba.py), den jeweiligen eigenen Stand und über die Standardeingabe unbeschriftete Aufgaben. Im temporären Ordner liegen exakt zwei Dateien. Ein Audit-Hook weist weitere Dateiöffnungen, Imports, Netzwerk- und Prozessaufrufe während der Messung zurück. Das ist eine Kontrolle der Abhängigkeiten und keine Sicherheits-Sandbox. Die Sollwerte entstehen außerhalb. Die numerische Tabelle enthält Frequenzen und eigene Koeffizienten, der Sprachkopf die eigenen quantisierten Merkmalsgewichte. Keine Fremdtokenizer, ursprünglichen Sensor- oder Spendernetze, Prüfantworten oder Textvektoren der Prüfmenge werden dafür geladen. Für die alten 38 Rechenwege wird in diesem Prozess die Auswahl bewertet. Ihre anschließende Rechnung bleibt im Studio beim Elternstand.

## Physik durch direktes Lesen von Gewichten

Die [Lehrumgebung](../scripts/quantum11ba.py) passt getrennte Ausgabekanten an 2.048 zufälligen Punkten an. Die Spender sind eigens trainierte kleine Spezialisten mit einer gemeinsamen Funktionsbasis. Das große Sprachmodell liefert keine physikalischen Gesetze. Pro Aufgabe gibt es drei Kandidaten.

- Ein Netz hat 300 Kosinusmerkmale mit verschiedenen Frequenzen, zufälligen Phasen und Faktoren bis zum Quadrat der zweiten Eingabe. Beim Lesen kanonisiert der Schüler umgekehrte Frequenzen, absorbiert die Phasen in Sinus- und Kosinuskoeffizienten und vereinigt gleiche Eingänge. So entstehen pro Aufgabe 39 Terme. Das ist eine algebraische Übersetzung einer bekannten Architektur.
- Ein beschädigter Kandidat hat dieselben Eingangsgewichte und zufällig vertauschte Ausgangskanten.
- Ein ReLU-Netz mit 192 Einheiten wird mit einem neu auf 768 synthetischen Netzen derselben Bauart wie in PT11AZ kalibrierten Gewichtsleser in 15 Chebyshev-Koeffizienten übersetzt. Die Leser haben unterschiedliche Ausdrucksmöglichkeiten.

Für jede Aufgabe wird erst aus 16 Beispielen ein quadratisches Modell geschätzt. Auf 32 weiteren Punkten bestimmt der Schüler die Lücke. Er wählt die größte absolute RMSE-Lücke. Das begünstigt Zielgrößen mit größerem Wertebereich, insbesondere den Bell-Wert. In zufälliger Reihenfolge testet er die übersetzten Kandidaten auf denselben 32 Punkten. Als Kosten werden 0,000001 pro gespeichertem Skalar zum Fehler addiert. Für die Annahme muss der tatsächliche Fehler unter 0,03 und unter dem Ausgangsfehler liegen. Nach acht Übernahmen endet der Lauf. Die unabhängige Prüfung verwendet 1.024 neue Punkte und ein weiteres Raster mit 81 Punkten einschließlich der Ränder. Die Referenz aus Dichtematrizen und Tensorprodukten weicht von den analytischen Lehrfunktionen um höchstens 1,34 × 10⁻¹⁵ ab.

| Fähigkeit | Von vier Läufen übernommen | Erster Stand |
|---|---:|:---:|
| Singulettkorrelation | 4 | ja |
| Bell-Wert bei Werner-Mischung | 4 | ja |
| Gleiche Messergebnisse im Singulett | 4 | ja |
| Positiver X-Ausgang | 4 | ja |
| Positiver Y-Ausgang | 4 | ja |
| Varianz von Pauli X | 4 | ja |
| Gemeinsames Plus im Phi-Plus-Paar | 4 | ja |
| Fidelität zu Plus nach Depolarisation | 2 | ja |
| Reinheit nach Dephasierung | 2 | offen |
| Null im Z-Basistest | 0 | offen |
| Heller Interferometerausgang | 0 | offen |
| Überleben nach Amplitudendämpfung | 0 | offen |

Alle 32 Übernahmen entfielen auf die intakte Kosinusarchitektur. Der gelernte ReLU-Leser gewann keine Auswahl. Die nahezu exakte Übertragung zeigt den Wert der passenden algebraischen Darstellung. Sie belegt keine allgemeine Fähigkeit, unbekannte Modellformate zu entschlüsseln. Die fehlenden vier Fähigkeiten im ersten Stand wurden wegen des Budgets ausgelassen. Der Schüler markiert sie als offen, wenn er die Frage richtig erkennt.

| Variante | Mittlerer RMSE auf übernommenen Aufgaben |
|---|---:|
| Bisherige lokale Näherung aus 16 Beispielen | 0,493805 |
| Direkte Unterrichtung aus allen 48 bekannten Punkten in der Frequenzbasis | 0,025248 |
| 16 Abfragen beim Spender | 0,396122 |
| 48 Abfragen beim Spender | 0,021681 |
| 128 Abfragen beim Spender | 0,001512 |
| Zerstörte Verbindungen | 0,688449 |
| Ursprünglicher Kosinusspender | 0,000000166 |
| Eigene Übersetzung nach Neustart | 0,000000166 |

Alle Tabellenwerte schließen das Raster ein. Auf den 1.024 Zufallspunkten allein liegt der mittlere RMSE der Übersetzung bei 0,000000134. Der größte absolute Fehler der Übersetzung einschließlich Raster lag unter 0,0000081. Die Übersetzung bewahrt die Genauigkeit des Spenders. Beim Übersetzen selbst gab es keine Funktionsabfragen. Diagnose und Auswahl verwendeten 48 bekannte Werte pro Aufgabe. Das vorherige Training der Spender und des ReLU-Lesers kostet zusätzlich Rechenzeit. Bei den Vergleichsregressionen gelten andere Datenmengen und eine andere Regularisierung.

**Wert der Auswahl.** Über alle zwölf Aufgaben, mit den ursprünglichen Näherungen für die vier offenen Aufgaben, sank der mittlere RMSE im Diagnosevergleich von 0,38229 auf 0,05309. Die Zufallsauswahl mit demselben Budget erreichte 0,11897. Der isolierte Stand speichert für die offenen Aufgaben bewusst keine solche Näherung. Die endliche Auswertung umfasst neun verschiedene übernommene Fähigkeiten und keine 32 verschiedenen Physikgesetze.

## Sprachzugang und Vergessen

Zwei eingefrorene Encoder, [Qwen3-Embedding-4B](https://huggingface.co/Qwen/Qwen3-Embedding-4B/tree/5cf2132abc99cad020ac570b19d031efec650f2b) mit 4.021.774.336 und [multilingual-e5-small](https://huggingface.co/intfloat/multilingual-e5-small/tree/fd1525a9fd15316a2d503bf26ab031a61d056e98) mit 117.653.760 Parametern, erhalten getrennte lineare Köpfe für dieselben deutschen Beispiele. Ein Kopf wertet die kontextuelle Darstellung aus. Ein weiterer mittelt direkt gelesene Eingangsgewichte. Der Schüler lernt aus den resultierenden Bewertungen. Er kopiert keine Transformerblöcke. Der lokale Merkmalsraum enthält Wörter und Zeichenfolgen aus den Unterrichtstexten und dem gesamten unbeschrifteten Angebot. Daher kennt bereits die Ausgangslinie die Häufigkeiten der englischen Merkmale.

Für die Forschung wurden **alle 120 Angebote pro Modell vorab berechnet**. 48 ist das Informationsbudget je Schüler und keine Angabe der tatsächlichen Encoderaufrufe. Die Schülerauswahl berücksichtigt die Unsicherheit des aktuellen eigenen Sprachkopfs, Abstand zu bisherigen Beispielen und Häufigkeit ähnlicher offener Fragen. Nach jeder Antwort wird neu bewertet. Pro Schritt werden aus den 68 zurückgehaltenen deutschen Kalibrierbeispielen Zuverlässigkeitswerte gezogen. Qwen löste 62 und E5 53. Die Wahl fiel 190-mal auf Qwen und zweimal auf E5. Das ist eine starke Konzentration. Die Modellwahl reagiert bislang auf deutsche Kalibrierung, nicht auf den späteren Erfolg in jeder einzelnen Disziplin.

**Erste Messung.** Die vier Läufe erhielten 44, 43, 43 und 43 richtige Zuordnungen von je 48. Trotz dieses Unterrichts ergaben sich zunächst nur 248,5 richtige Zuordnungen von 336 gegenüber 248 vor dem Lernen. Reine Zufallsauswahl kam auf 252,25. Die Übernahme verdrängte im Mittel 19,75 vorher richtige Antworten. Besonders schwer wog der Verlust aller neun früheren Treffer bei zwölf englischen Fragen zu sechs nicht weiter unterrichteten Klassen. Dieses Resultat bleibt im [ersten Stand](evidence/pt11/assimilation11ba/child.json) dokumentiert.

**Korrektur.** Der [vor der Nachprüfung festgelegte Versuch](PT11BA_PLAN.md) verwendet dieselben 48 Antworten. Der Schüler blendet einmal jeweils ein Beispiel und einmal alle Beispiele gleicher Spenderklasse aus. Er wählt die Stärke der Sprachänderung anhand der Treffer bei dieser Wiederholung. In allen vier aktiven Läufen wählte er 25 Prozent. Er integriert die Änderung in eine einzelne eigene Gewichtsmatrix. Keine zusätzlichen Spenderabfragen. Das ist eine Prüfung gegen Spenderurteile, die ihrerseits Fehler enthalten können. Die ersten 336 Fälle sind ab diesem Zeitpunkt Entwicklungsdaten. Die Folgeprüfung mit 42 weiteren Fragen umfasst 30 englische Rechenfragen und zwölf englische Physikfragen aus derselben Redaktion.

| Verfahren, Mittel über vier Läufe | Richtige von 336 | Richtige von 42 |
|---|---:|---:|
| Vor zusätzlichem Unterricht | 248 | 25 |
| Freie Auswahl, volle Änderung | 248,5 | 25 |
| Zufallsauswahl, volle Änderung | 252,25 | 24,75 |
| Zufallsauswahl mit Schutz | 255 | 26 |
| Freie Auswahl mit Schutz | **261,5** | **29,25** |
| Nur Qwen, gleiche Fragen mit Schutz | 262 | 29,25 |
| Nur E5, gleiche Fragen mit Schutz | 251,5 | 24,75 |
| Aus Eingangsgewichten gelesene Bewertungen mit Schutz | 243,75 | 25,25 |
| Vertauschte Antworten mit Schutz | 245,25 | 24 |
| Richtige Unterrichtsziele mit Schutz | **263** | **32** |

Die letzten fünf Vergleiche wurden ergänzend mit denselben Schutzregeln gerechnet. Direkter, korrekter Unterricht schnitt am besten ab. Die freie Spenderwahl bietet gegenüber Qwen allein hier keinen belegten Vorteil. Der Vorteil der freien Fragenwahl mit Schutz gegenüber der Zufallsauswahl ist bei vier Läufen ein Hinweis. Der Einfluss des Schutzes ist deutlich größer. Nach der Korrektur gingen vier vorher richtige Antworten je Lauf verloren. Acht der neun alten Treffer in den ausgesparten Klassen blieben erhalten. Auf den sechs zusätzlichen Fragen derselben Klassen fiel der Mittelwert von fünf auf drei. Der Schutz löst das Problem des Vergessens noch nicht vollständig.

## Was kann der konkret gespeicherte Schüler?

Der [geschützte Stand](evidence/pt11/assimilation11ba/protected.json) ist der vorher festgelegte erste Lauf mit Seed 11641. Er umfasst 412.096 Byte zusätzlich zum alten Studio. Nach dem isolierten Start erreicht er 262 von 336 und 27 von 42. Bei den 48 sprachlichen Physikfragen ordnet er 38 dem richtigen Verfahren zu. 25 von 48 löst er mit korrektem Verfahren und einem Zahlenfehler unter 0,03. Die vier offenen Fähigkeiten begrenzen die erreichbare Zahl in diesem Versuch auf 32. Die bloße Kenntnis einer Bezeichnung ist keine übernommene Rechenfähigkeit.

## Grenzen und Konsequenz

Ein neuer Schülerkopf darf bei erfolgreichem Gewichtslesen übernommen werden und bei ungenügendem Zugang offen bleiben. Im nächsten Versuch sollte der Schüler entscheiden, wann er eine Rückfrage, einen weiteren Beobachtungspunkt oder eine alternative Darstellung benötigt. Die Messung muss über die vorbereiteten zweidimensionalen Funktionen hinausgehen. Für eine Diskussion auf Expertenniveau fehlen insbesondere selbst erzeugte, überprüfbare Herleitungen, saubere Angabe von Annahmen und die Fähigkeit, konkurrierende Erklärungen zu unterscheiden. Es gab weder ein Training mit fünf Milliarden eigenen Parametern noch eine Änderung des Weltbildkerns.
