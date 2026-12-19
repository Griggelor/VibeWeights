# Aktive Forschungs- und Entwicklungsroadmap

[Learning Lab · Lehrplan und Messwerte](LEARNING_LAB_PLAN.md) · Versuch 01 abgeschlossen. 22/22 bestimmbare Antworten fälschlich verweigert, davon 10 bei null Takten. Nächster Schritt ist der Vergleich mit expliziter Regel und Rechenbeispiel vor jeder komplexeren Lernaufgabe.

**Stand 19.12.2026 · Priorisierte operative Planung.** Keine neue Architekturfreigabe, keine Änderung der bisherigen wissenschaftlichen Abnahmen. [Aktueller Status](CURRENT_RESEARCH_STATUS.md) enthält Messwerte, genaue Originale und PR-Identitäten; [FSA-Vertrag](FSA_FISHER_AWARE_SUBSPACE_ASSIMILATION.md) beschreibt den neuen Fisher-Forschungsstrang. [Vorheriger Stand](https://github.com/Griggelor/VibeWeights/blob/c8349749a6c5ea8abaa1ac562927cf0053639a9b/docs/ACTIVE_ROADMAP.md) bleibt unverändert abrufbar.

## Ziel und Priorisierungslogik

Die fünf ursprünglichen Ziele bleiben: Environment, Bootstrap-Intelligenz, Assimilation, Forschung, Neugier/Exploration. Oberste Forschungspriorität gemäß Nutzerpräzisierung 13./14.12.: evolutionäres Lernen aus natürlicher Sprache im gemeinsamen Environment, mit unmittelbarer scoped Wissensaufnahme und dauerhafter parametrischer Kompetenz. Population statt monolithischem Lernsystem; keine zentrale kognitive Auswahl, globale Vertrauens-/Fitnessmetrik oder verpflichtende Zentralinstanz. [Architektur](https://github.com/Griggelor/VibeWeights/blob/aca08b6ca0cd3c504521634b86246c7efa5972b7/docs/POPULATION_FIRST_LEARNING_ARCHITECTURE.md), [Konversation](https://github.com/Griggelor/VibeWeights/blob/aca08b6ca0cd3c504521634b86246c7efa5972b7/docs/EVOLUTIONARY_CONVERSATIONAL_LEARNING.md), [offene Geburt](https://github.com/Griggelor/VibeWeights/blob/aca08b6ca0cd3c504521634b86246c7efa5972b7/docs/OPEN_EVOLUTIONARY_BIRTH_AND_SOCIAL_MATURATION.md), [Weltmodell](https://github.com/Griggelor/VibeWeights/blob/aca08b6ca0cd3c504521634b86246c7efa5972b7/docs/EVOLUTIONARY_WORLD_MODEL.md), [rekursive Organisation](https://github.com/Griggelor/VibeWeights/blob/aca08b6ca0cd3c504521634b86246c7efa5972b7/docs/RECURSIVE_EVOLUTIONARY_REASONING.md).

P0 = kritischer Pfad/Integrität; P1 = hoher Hebel parallel oder nach P0; P2 = abhängig von vorherigem Kompetenznachweis; P3 = langfristig, keine vorzeitige Ressourcenbindung. Operative Reihenfolge, nicht neue wissenschaftliche Gates oder Ersatz älterer P0–P3-Programme. Keine Kalender-ETA ohne Ressourcenmessung. Begrenze gleichzeitig laufende teure native Fits; CPU-Referenzen, Originalaudit, Integrationsarbeit und FSA-0 parallel. Mehr Schritte sind nur sinnvoll, wenn neue Ergebnisse voneinander unabhängig sind.

## Lieferziel – adaptiver Dialog und Weltmodell (19.12.2026)

Die erste vertikale Integration ist [PR882](https://github.com/Griggelor/VibeWeights/pull/882) auf dem Stand von PR879. [Anleitung](https://github.com/Griggelor/VibeWeights/blob/3394e1112a69e2cb1b3ad358944dafdad11fdbd5/docs/MEMORY_CHAT_DE.md). Der deutsche Terminaldialog nutzt das bestehende Application-Journal für Farbe und Standort, explizite Annahme, Ablehnung, Korrektur und Wiederaufnahme. Der Objektbezug endet beim Prozesswechsel. Der aktuelle Wert überlebt ihn. Der Dialog ist experimentell und arbeitet mit einer festen Grammatik. PR881 ist ein separater Messzweig.

| Reihenfolge | Nächster konkreter Nachweis | Was als Fehlschlag zählt |
|---|---|---|
| 1. Texteingang | Die vorhandene semantische Brücke aus PR617 parallel zur Grammatik betreiben. Auf frischen deutschen Umschreibungen zuerst nur Vorschläge erzeugen. Person, Welt, Objekt, Relation und Wert vor Bestätigung anzeigen. | Unbemerkter Wechsel von Objekt oder Relation, ungefragte Übernahme, Zugriff über Weltgrenzen |
| 2. Dialog über Zeit | Dieselbe Episode mit Ablenkung, Pronomen, Korrektur, Ablehnung, Neustart und konkurrierender Änderung über das Journal fahren. Schriftliche Quelle und aktive Revision getrennt ausweisen. | Alte Antwort nach bestätigter Korrektur, Vermischung von Personen, erfundene Antwort bei fehlender Quelle |
| 3. Vorhersage | Zwei fiktive Welten mit entgegengesetztem Mechanismus, gleichen Namen und getrennten Beobachtungen. Vor Auflösung Folge einer Intervention vorhersagen, dann eine widersprechende Beobachtung einführen. | Wiederholen einer Beobachtung ohne neue Vorhersage, Aktualisierung der falschen Welt oder pauschale Enthaltung |
| 4. Parametrischer Transfer | Erst nach stabiler Basis dieselbe Kompetenz an einem isolierten Nachkommen mit entzogenem Journal und ohne Regeltext testen. Unveränderten Parent, identischen Klon und Abruf aus Journal getrennt auswerten. | Verlust von Kontrollwissen, fehlende Übertragung auf neue Objekte oder bloße Wiederholung der Trainingsformulierung |

Ausgangsevidenz: dev536 beantwortete bei halber Änderungsstärke in beiden Welten je 2/2 direkte Regelfragen. Die Bereichskontrolle fiel jeweils auf 0/1, in einer Welt auch die Retention auf 0/2. Kein vollständiger kausaler Transfer mit Erklärung. Dev656 zeigt, dass selbst nahezu vollständige geometrische Erfassung der untersuchten Richtung keine zuverlässige Anwendung belegt. Dev676 verbesserte die Revisionsantworten von 8/16 auf 12/16 mit explizitem Status, bei verzweigten Revisionen blieben es 0/2. Ein gelerntes, verallgemeinerndes Weltmodell bleibt offen.

### ESA2s – freie Antwort und Sequenzbewertung

[PR881](https://github.com/Griggelor/VibeWeights/pull/881) und retrospektive Schreibweisenkontrolle [PR883](https://github.com/Griggelor/VibeWeights/pull/883). Zwei vertauschte Welten, je sieben diagnostische Fälle. Alle 14 freien Antworten korrekt. Die Rangfolge der drei exakt geschriebenen Sequenzen einschließlich EOS traf 11/14 bei amber, indigo, Unknown und 13/14 bei Amber, Indigo, Unknown. Gleiche Prompts, identische freie Tokens und unveränderte Unknown-Scores über beide Messungen. Keine unabhängige Replikation, keine Auswahl anhand dieser Fälle. Neue Ortsnamen, gleiche Frageschablone und explizite Regeln. Kein Nachweis für freien Sprachtransfer oder Gewichtserwerb.

In Indigo known-1 bevorzugte der erste Token Indigo gegenüber Unknown um 0,25 natürliche Logarithmuseinheiten. Der zweite Indigo-Token kostete 0,0000012, der Abschluss 0,4460 gegenüber 0,1067 für Unknown. Dadurch lag die gesamte Indigo-Sequenz 0,0893 hinter Unknown. Die freie gierige Ausgabe blieb korrekt. Für zukünftige Vergleiche Schreibweise, Tokenisierung, EOS-Beitrag und freie Leistung getrennt ausweisen. Keine weiteren Varianten auf diesen Fällen.

Beide nativen Läufe mit jeweils 14 freien Generierungen und 42 Sequenzbewertungen plus exakter Wiederholung im neuen Prozess. ZIP-SHA, CRC, Berichtsbindung, Tokenterme, Rangfolge und Promptwiedergabe geprüft. Alle CPU-Matrizen bestanden, einschließlich PR882 mit 1342 Tests je geprüftem Linux- und Windows-Protokoll. Keine Zusammenführung.

- PR881 amber [17312983477](https://github.com/Griggelor/VibeWeights/actions/runs/50495893138/artifacts/17312983477) sha256:212cf3214b1a3c7ab7a9432e4270e46a00f568af81c264a6c3092f56eaccc885
- PR881 indigo [17313002599](https://github.com/Griggelor/VibeWeights/actions/runs/50495893138/artifacts/17313002599) sha256:0aea28ff7385fc5099ccb0d997f67eee7810c41f21b4d1b200ed6faaf3a08c44
- PR883 amber [17314815156](https://github.com/Griggelor/VibeWeights/actions/runs/50497190404/artifacts/17314815156) sha256:bb31d3eb697452e64b7eb28d8d9698d57d23c957f09bd5b91e7c9bbfb0f675ea
- PR883 indigo [17314231860](https://github.com/Griggelor/VibeWeights/actions/runs/50497190404/artifacts/17314231860) sha256:575b10ffe105ac5a3fd83c4b5df236e0e2051c6295227ce68bcd4afd87f0b7f3

## Entscheidung vom 18.12.2026

Entwicklungsstopp in ESA2q geprüft. Originale dauerhaft sichern. P0-B und P0-C gemeinsam bearbeiten. P0-D dient als Vergleich ohne Gewichtsanpassung. P0-E bleibt unabhängig. Keine weitere native Optimiererserie, bis eine Intervention die beiden Fehlerarten auf Entwicklungsdaten trennt. FSA und LGM bleiben begrenzte numerische Arbeiten ohne Kompetenzanspruch.

### ESA2p – warum die Wiederholung hier endet

- PR834 variierte die Enthaltungsanweisung, PR846 untersuchte bereits Ersttoken-Margen. PR849 erreichte bei Lantern 2/4 Erwerb und 4/5 Kontrollen. PR854 verbesserte die Gesamtzahl auf 11/12, verschlechterte aber die Zuordnung zum richtigen Geltungsbereich von 2/2 auf 1/2. Das sind verschiedene Versuche, keine gemeinsame Stichprobe.
- PR868 wählt mit choose immer einen Arm. In den Originalen aus PR875 beantworten alle vier Entwicklungsarme das bekannte und das unbekannte Gegenstück mit Unknown. Alle vier nennen in Fall c den Wert des fremden Orts. Nur Tiles original und beide Disks-Arme lösen zusätzlich die lokale Ausnahme b. Damit fehlt bei allen die Unterscheidung bereits vor Held. Das erklärt keine interne Ursache und sagt keine einzelne Held-Antwort voraus.
- Nachprüfung mit `unzip -p ARCHIV.zip report.json | python scripts/esa2p_screen.py` pro Original. Die neue Regel ist retrospektiv entwickelt und für den nächsten Versuch vorgeschlagen. Sie verändert weder PR868 noch dessen historische Auswahl. Vier Fälle sind ein Mindesttest, kein Generalisierungsnachweis.

### ESA2r – Standardregel und Antwortformat getrennt

[PR879](https://github.com/Griggelor/VibeWeights/pull/879) auf PR877, Commit 8b2169f4234f691b750fc42ad6a5c7f5946b4fc2. [Nativer Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/50259694067) und CPU 50259693967 bestanden. 49 + 42 Generierungen mit eingefrorenem Phi, jeweils identisch im zweiten Prozess. ZIP-SHA, CRC, Cold-Berichtbindung, Prompts und alle Einzelbewertungen nachgeprüft. Rohtext, neue Orte, vertauschte Farben. „Answer:“ beendet die Nutzernachricht vor dem Chat-Template-Antwortbeginn. Keine vorgegebene Modellfortsetzung.

| Variante | Amber Entwicklung | Amber Abschluss | Indigo Entwicklung | Indigo Abschluss |
|---|---:|---:|---:|---:|
| Unverändert | 7/7 | 6/7 | 7/7 | 5/7 |
| Explizite Standardregel | 7/7 | 7/7 | 7/7 | 5/7 |
| Answer: | 6/7 | gesperrt | 6/7 | gesperrt |
| Beides | 7/7 | 6/7 | 6/7 | gesperrt |

Auf Entwicklung ohne Antwortzusatz kein Unterschied durch die Standardregel. Der Antwortzusatz allein kostet in beiden Welten den umgekehrten bekannten Fall (Unknown). Mit Standardregel bleibt dieser Verlust in Indigo. Alle drei Entwicklungsfehler sind falsche Enthaltungen.

Amber Abschluss: Im umgekehrten bekannten Fall endet die Basis am Tokenlimit mit einem Satz mit Unknown, die Kombination antwortet Unknown. Indigo Abschluss: Alle vier Fehler betreffen die Ausnahme. Die richtige Farbe amber steht jeweils im Satz, dreimal ohne Abschluss innerhalb von zwölf Tokens, einmal mit Abschluss. Keine nachträgliche Aufwertung. Die kleine gepaarte Stichprobe erlaubt keine allgemeine Rangfolge. Kein Arm erfüllt beide Welten. Keine Gewichtsanpassung.

**Entscheidung:** Promptvarianten hier beenden. Im nächsten frischen Test freie Antwort und vorab festgelegte vollständige Antwortsequenzen inklusive EOS am selben Modellprompt vergleichen. Pro Fall log-Wahrscheinlichkeiten beider Farben und Unknown, Tokenlänge, Abstand zur zweitbesten Sequenz sowie freie Ausgabe getrennt protokollieren. Kein Zwangsdecoder für das Kompetenzgate. Ein richtiger Kandidat im geschlossenen Vergleich allein belegt keine freie Fähigkeit. Bei wiederholtem Unknown auch im Kandidatenvergleich weiter die Regelzuordnung untersuchen.

- amber 17211078918 sha256:410cdbf67bfe5eeeff44c6632a66a3fb0037d1fdb57f2614c141406b098c878c
- indigo 17211480056 sha256:49a9e4ff79e61df636f0f1d5b6aac4b03a59f5e2a8fb9e5028cf4ef4d0789b8c

### ESA2q – Ergebnis und nächste Entscheidung

[PR877](https://github.com/Griggelor/VibeWeights/pull/877), Stand e92516d25b0f96eddb892b5d17246bd6754e81e1 auf PR854. [Lauf 50256548451](https://github.com/Griggelor/VibeWeights/actions/runs/50256548451) mit eingefrorenem Phi, 35 Generierungen und 35 exakten Wiederholungen in frischen Prozessen. Beide ZIP-Prüfsummen, CRC, Berichtbindung und unabhängige Neuauswertung der gespeicherten Antworten geprüft.

| Welt | Rohtext Dev | Gruppiert Dev | Abschluss |
|---|---:|---:|---|
| Amber | 7/7 | 6/7 | nur Rohtext 5/7 |
| Indigo | 6/7 | 5/7 | beide gestoppt |

Alle vier Varianten bestanden die beiden Fremdort-Fälle und den leeren Fall auf Dev. Drei scheiterten bei umgekehrter Reihenfolge am bekannten Ort ohne Tagesausnahme. Amber Rohtext scheiterte auf neuen Ortsnamen bei beiden Reihenfolgen genau dieses Falls. Alle sechs Fehler waren ungültige Ausgaben unter der Einwortregel. Zwei endeten mit Unknown trotz bekannter Standardregel. Drei waren unvollständige Erklärungen. Indigo gruppiert nannte bei einer Ausnahme die richtige Farbe im Satz. Keine nachträgliche Aufwertung. Keine Evidenz für einen Vorteil der Gruppierung. Die Gewichtsanpassung bleibt ausgesetzt. Dieser Kontexttest erklärt die früheren Fehler nach Training noch nicht.

In ESA2r geprüfter Plan ohne Training auf frischen Orten: explizite Rückfallregel („wenn es keine heutige Ausnahme gibt, gilt der Standard“) gegen bisherige Formulierung kreuzen mit neutralem Antwortpräfix vs unverändertem Ende. Werte und Reihenfolge tauschen. Einworttreffer, Abbruch, falsche Enthaltung und falsche Farbe getrennt erfassen. Nur prospektiv fixierte Entwicklungserfolge weiterführen.

- amber 17209820157 sha256:cf2251755d034a898843f213940067ad7a46d4527841a3cf927c0abf04ae0ee4
- indigo 17207894556 sha256:71afc95b8391a7348be28ea8fac2f119286dc929431d607042110c49590741ff

### Ursprünglicher Vergleichsplan (durch ESA2q konkretisiert)

Vorab frische Ortsnamen und vertauschte Werte einfrieren. Dieselben Fragen mit korrekter, fremder und fehlender Regel sowie lokaler Ausnahme paaren. Zuerst eingefrorener Parent mit Rohtext gegen denselben Parent mit lokal nach Ort gruppierter Evidenz, identische Fakten und keine Ziellabels im Zusatz. Reihenfolge ausbalancieren. Getrennt korrekte Sachantworten, falsches Unknown, fremde Übernahmen und Ausnahmen zählen. Wenn beide Varianten scheitern, zuerst Evidenzzuordnung untersuchen. Bei erfolgreichem Parent denselben Test vor und nach Gewichtsanpassung durchführen, um neu entstandene Fehler zu isolieren.

Für denselben ESA2n-Entwicklungssatztyp vor jeder Held-Auswertung screen(task, development) aufrufen. Nur vollständig korrekte Arme dürfen an der vorab fixierten Auswahl teilnehmen. Bei leerer Liste STOP_BEFORE_HELD protokollieren und ohne Held-Zugriff beenden. Im nächsten Runner mit einem Test absichern, der jeden Held-Aufruf im Stoppfall fehlschlagen lässt. Andere Schemata benötigen eigene vorab fixierte Fälle. Verbrauchte Familien nur zur Diagnose verwenden.

## P0 — unmittelbarer kritischer Pfad

| Paket | Warum jetzt / nächster konkreter Schritt | Abnahme / Stopp |
|---|---|---|
| P0-A Evidence closure + Reconciliation | 42 originale ZIPs vorbereitet/verifiziert; dauerhafte Ablage und weitere autorisierte Originale offen. Dev674/675 Originale geprüft. Main dev350 vs beide Forschungsfrontiers auflösen: PR-Abhängigkeitskarte mit exaktem Basis- und Head-Pin, fehlenden/konfliktträchtigen Änderungen, jeweiligen Workflows und eigenständigen archivfähigen Ergebnissen. Historische dev351 Theta Refusal nicht blockblind umgehen. | Original ZIP/CRC/hash, Rechte, Cold-Art eindeutig; keine Ablaufverluste. Kleine genaue Integrationspakete, combined-base CI und main-CI. Keine pauschale Merge-Kette, kein Merge allein auf grünem altem Head. |
| P0-B Optimierungsstabilität | ESA2i First-Token-Kontrast verschlechtert eigenes Ziel; ESA2j erreicht nur 2/4 Erwerb bei 4/5 Kontrollen. Keine weitere ad hoc Lernzielgewichtung. Originale je einzeln retrospektiv: per-step Gesamt-/Stratum-Loss, Gradienten-/Update-Norm, cap-Auslastung, EOS/Sequenz, Richtungskonflikt; getrennte Same-Host Diagnose Capsule Original/Refactor bei exakt gleicher Basis/Inputs (beide Materialidentitäten erhalten). Prüfe kleineren kontrollierten Step bzw. vorab fixierten Trust-Region-/Backtracking-Arm nur auf Praxis/Dev, Kosten inklusive Versuche, keine Held-Checkpointwahl. | Exakte native Probe der neuen Zielfunktion, nachvollziehbare finite Trajektorie, unabhängige Material-/Cold-Receipts. Kein Erfolg allein durch niedrigeren CE; keine Wahl nach verbrauchten Held-Antworten. |
| P0-C Frische scope-sensitive Lernkohorte | ESA2n Tiles/Disks eingefroren, ESA2o abgeschlossen, beide Familien am Kontrollgate gescheitert; disjunkte Praxis/Dev/Kalibration/Final-Held, gleiche Frageformen bei unterschiedlichen Scope und bedingtem Gegenwert, vollständige Antworten inklusive EOS, unbekannte/fehlende Evidenz, echte Parent-Anker. Kontrolliert native CE vs beste auf Dev fixierte Variante, matched exposures/steps, Rang/Layer/compute separat. Aus bereits beobachteten Capsule/Lantern keine Bestätigung ableiten. | Bestehendes ESA-Quellgate unverändert: Parent <=1/4 Erwerb, Child >=3/4, >=2 gepaarte Gewinne, 0 Verlust, alle 5 Kontrollen korrekt; unabhängige Cold, zwei getrennte Familien und ausreichende neue Replikation vor größerer Behauptung. Bei Scheitern Diagnose, keine Pooling- oder Gate-Lockerung. |
| P0-D Lokale Evidenz und kollektive Kompetenz | Dev673 lokale typed state11/12 vs8/12: Abstention erfolgreich, falscher Scope neu fehlerhaft. Originalaudit; frische gematchte Fälle (equal rank, widersprechende Korrektur, veraltete/mehrdeutige Scope, report-only, fehlend, helpful), separate local authorized views. Unaufgelöst als Status erhalten, keine zentrale Siegerwahl und keine erzwungene Textausgabe. Unterscheide Kenntnis, Evidenzstatus, Antwortfreigabe und unabhängigen Verifier; richtige Enthaltung ≠ richtige Sachantwort. | Native Gruppen-/Individualverhalten, Abstention/false release/Retention, öffentliche Kausalität, Replay und echte Cold. Keine bisherige Kontrollfähigkeit verlieren; keine Bewertung zurückgehaltener Texte. Stipulierte Tiers nicht als gelerntes Vertrauen darstellen. Anschließend lokale Zustandsintegration in tatsächliche Population separat. |
| P0-E Canonical runtime | Dev674/675 tatsächliche Legacy/Canonical Originale und alle vier Köpfe strikt verifiziert; keine semantische Verbesserung; echte öffentliche Exposition und native Kosten getrennt. Prüfe Marker-/Transaktions-/Cold-Recovery und historische Kompatibilität, nicht nur Fixture. | Exact canonical fit und score für gleiche Features, keine Profilvermischung. Legacy-Default unverändert. Andere Köpfe/Features noch nicht kanonisch. Semantische Verbesserung nur bei tatsächlichem paired Nutzen; bei negativem Ergebnis numerischen Vertrag getrennt behalten. |

## P1 — parallel mit begrenztem Budget

| Paket | Abhängigkeit | Arbeit und Exit |
|---|---|---|
| P1-F FSA-0 | sofort unabhängig | Implementiert PR858, Linux/Windows und full CPU PASS; mathematische Referenz und deterministic matched-displacement controls gemäß [FSA](FSA_FISHER_AWARE_SUBSPACE_ASSIMILATION.md). Exakte Tiny-Fisher/KL, Kreuzterme, Sensitivitätsmasken, negative Fälle. Keine Quellen zusammenführen. |
| P1-G FSA-1 + FSA-3 | FSA-0 | Tatsächlicher Phi-Parent letzter Down-Proj, öffentliche neue Kalibrations-/Validierungsprefixe; synthetische Richtungen und einzeln erlaubte alte Diagnosen. Full vocab KL und lokale Gram-Approximation, BF16 vs FP32, memory/timing, Unsicherheit. Die aktuelle left-factor ABI hat 12288 Freiheitsgrade; kleine ESA-Core-Basis separat, keine dichte Gesamt-Fisher. Keine neue Zielfunktion ohne eigene unabhängige Gradientprobe. |
| P1-H FSA-2 | FSA-1 | Einzel-/synthetische Reversion vs matched Skalierung/Random/diagonal-saliency, tatsächlich erreichter Budget/rounded displacement, native Drift + funktionale Anker. No pooling unqualified. Bei keinem Nutzen stoppen statt Masken an Held anpassen. |
| P1-I Schnellere native Referenz in der Lernstrecke | P0-B, unabhängige numerische Evidenz auf 2 vollen Basis-Caches vorhanden | Prospektive neue Praxis-only Basis/Objective-Probe: actual native full zero/nonzero vs independent VJP, auch relevanter Nichtnullpunkt und matched optimizer trajectory. Exakte CE/Logits, bestehende .02/.999 bounds, neue per-step/Material/Behavior-Abnahme vorher fixieren. Volle Referenz als Fallback/gezielter Audit behalten; kein generischer speedup-Anspruch. Kosten inkl Cache/Kalibration. Erst danach optionaler schneller Prüfpfad, nicht stilles Ersetzen. |
| P1-J Lokale soziale Lernrepräsentation | P0-D/E Originalresultate | Lexical sketch dominiert Praxis-Trennung; falsche held Rangordnung nicht durch threshold lösen. Neue öffentliche Praxis-Signale zu scoped evidence, Unsicherheit, korrigierender Rezeption und kausaler Wirkung; matched alte features/ablated features/neue repräsentation, native Exposition und Kosten. Kein Owner-ID Shortcut, keine withheld labels, keine feste zentrale Rangliste. |
| P1-K Zielplattform und Environment | parallel falls tatsächlicher Host zugänglich | [Windows 11/Strix Halo 96 GiB](TARGET_WINDOWS_STRIX_HALO.md): versions-/device-pinned GPU ohne stillen CPU fallback, [Target suite](TARGET_DEVICE_SUITE.md), CPU vs BF16/FP32/Q8 wo qualifiziert. Physische UMA/RSS/working set/device allocated/reserved/peak getrennt, resident/reload/latency/throughput. Gemeinsame Anwendung/Studio-Engine-Expert-Data, scoped Ledger und verifizierte Release-Grenze. Kein GPU-PASS ohne Hardware. |
| P1-LGM-0/1 Lokale Lernoperatoren | LGM-0 unabhängig; LGM-1 nach LGM-0 und FSA-0 PR858 | [LGM-Vertrag](LGM_META_LEARNING_ADAPTATIONS.md): Ridge und Fisher-Ridge in kleiner Richtungsbasis, unabhängige FP64 Referenzen, matched Displacement, negative Fälle. Keine native Fit-Freigabe, kein Pooling. |

## P2 — nach den vorgelagerten Gates

| Paket | Voraussetzung | Abnahme |
|---|---|---|
| P2-L Qualifizierte ESA/FSA-Assimilation (FSA-4) | Zwei frische unabhängig qualifizierte und explizit poolbare Quellen mit identischer Parent-/ABI-Identität; FSA-1–3 numerisch | Bestehende source-withheld ESA2b-Controls (individuell, gemeinsame Basis, beide Reihenfolgen, additive/arithmetische Kontrolle) plus präregistrierte Drift-Arme. Stored/live bytes, source withdrawal, native Free-Generation, beide Kompetenzen/Komposition/Retention, tatsächlich materialisierte Identitäten, Cold und kausaler Nutzen. Fail closed, keine vorherigen negativen Quellen poolen. |
| P2-M Funktionale Retention beim Lernen (FSA-5) | FSA-1/3 und stabile neue Objective-Probe | Rehearsal/ordinary L2 vs beschränkter Fisher-/KL-Trust-Region auf geschützten Ankern. Neue Dev/Kalibration und frischer Holdout; gewünschte Veränderung nicht bestrafen. Gleiche Ressourcen, unabhängige Source-Gates. Keine pauschale Fixierung auf Basismodell. |
| P2-N Native freiwillige Mitgliedschaft und Rekursion | P0-D/E und P1-J belastbare soziale Signale | Dev637 voluntary membership und adaptive Tiefe im tatsächlichen Environment: private/group/intergroup/global reflection, matched work/exposure, causal marginal utility, reliable halting/verification, rare competence. Keine global cognitive Top-K, kein permanenter Lehrer. |
| P2-O Language / Knowledge / ABA | P0-C/D plus funktionaler Anwendungspfad | K1/K2, L1/L2, DL1–4 separat: unmittelbare scoped Aufnahme und Revisionsnachweise im Ledger, freie Paraphrasen/mehrstufige Aufgaben, neue Kompetenz bei entzogener Quelle. Heterogene latente Adapter nur mit unabhängigen Ankern, falscher Translation/Embedding-only Baseline, keine algebraische Addition inkompatibler Gewichte. |
| P2-LGM-2/3/4 | P0-B, native FSA-Evidenz, LGM-1; danach Paper/Code/Lizenz und jeweilige Kompetenzgates | Native Vergleichsarme, danach optionales Meta-Learning und unabhängige Aufgaben-/Scope-Generalisation. Siehe [LGM](LGM_META_LEARNING_ADAPTATIONS.md). |

## P3 — langfristige evolutionäre Entwicklung

- LGM-5/6: optionale lokale vererbbare Lernoperatoren und Evolution der Lernfähigkeit erst nach LGM-4; keine zentrale Instanz.

- FSA-6: mehrere nachweisbare Generationen, unveränderlicher Parent/letzter qualifizierter Vorfahr/Baseline/geschützte Anker, reversible Konsolidierung und Archivierung, Retention/Kausalität/seltene Kompetenzen.
- FSA-7: freiwillige lokale funktionale Kompatibilität als optionaler Paarhinweis; keine zentrale Partnerwahl. Vergleiche Rekombination, Mutation, eigenständige Geburt, direkte Generation und Assimilation als verschiedene Evolutionspfade.
- Generalisierte Research/Curiosity: autonome evidenzgebundene Revision und neue begrenzte Experimente, kein Orakelzugriff, getrennte Budgets und unabhängige Erfolgsmessung; optionaler LGM als lernender Teilnehmer, nicht verpflichtende Zentralinstanz. Mehr Experten nur bei gemessenem kollektiven Nutzen.

## Nächste Arbeitsrunde in dieser Reihenfolge

1. **P0-A:** Originale von ESA2o PR868/LGM2a PR869 geprüft, drei ZIPs separat sichern; PR870 hat weitere zehn Archive verifiziert (42 vorbereitet, nicht dauerhaft abgelegt). PR871 unabhängiges mathematisches Integrationspaket: drei fokussierte Workflows PASS; combined-base CPU50154968806 PASS, nun exakten Main-Stand und Dokumentationsoverlay prüfen. PR864 historische Abhängigkeitskarte gezielt aktualisieren, kein pauschales Merge.
2. **P0-B/C:** ESA2s abgeschlossen. Nächster Schritt ist der Vergleich von freier Sprache und Grammatik am selben Dialogjournal. Keine weitere Promptserie.
3. **P1-F/G/H:** FSA0/1 und FSA1b Originalaudit abgeschlossen. Drei Kalibrationspräfixe reichen nicht für zuverlässige Abdeckung. Frische, breitere Kalibration/Validierung, exakte BF16/FP32 Pfade und tatsächlich gleiche Änderungsnormen getrennt untersuchen; FSA2 Reversion erst mit expliziten Kontrollen. Keine Fisher-Garantie aus drei Präfixen.
4. **P1-LGM:** LGM0/1 und Pareto PR866/867 auf Linux/Windows bestanden. LGM2a ohne messbare Kalibrations-Margenänderung, LGM2b PR873 CI bestanden. LGM2c zuerst auf Praxisdaten mit zentralen FP32-Differenzen gegen Autograd prüfen. BF16-Faktor und Merge getrennt gegen unveränderten Parent messen, Nullschritt und beide Vorzeichen einschließen. Bei fehlender Auflösung keine Rangfolge ableiten. Danach prospektive native CE-Jacobian/Gradient-Probe und tatsächliche Praxis-CE- sowie Rundungsdiagnose in einer frischen kleinen Basis. Erst nach geprüften Referenzen semantische matched Adam/Ridge/Fisher-Arme. Volltext/Code/Lizenz des Papers arXiv:2612.23287 noch offen; eigene Verfahren ausdrücklich keine Replikation.
5. **P0-D/E:** Dev674/675 originale kanonische Replay-Integrität abgeschlossen, kein semantischer Nutzen. Dev676 12/16 vs 8/16, Fork0/2 beiderseits; frische getrennte Evidenzsichten und Konflikt-/Revisionsexperimente vorbereiten, keine erzwungene zentrale Antwort.
6. Erst nach positiven unabhängigen Quellgates und expliziter Pooling-Freigabe Assimilation. K1/K2, L1/L2, DL1–4, ABA, native freiwillige Organisation und physische Geräteabnahme bleiben eigene Abnahmen.

## Arbeits- und Integrationsdisziplin

Jeder Kandidat: exakter Ausgangscommit, Materialrechte, feste Praxis/Dev/Kalibration/Final-Held, Kontrollarme, Seeds, Caps, Ressourcen-/Zeitmessung und vorab definierte Akzeptanz/Refusal. Originale, negative Resultate, technische Fehler und Cold-Typen erhalten. Ein erfolgreiches CI-Programm kann ein korrektes wissenschaftliches Refusal enthalten. Kein held-basiertes Tuning und kein Nachträgliches Umdeuten. Keine historische Materialsubstitution; unabhängige native Cold-Regeneration vs historischer Receipt-Replay unterscheiden.

Main und P0/ESA/FSA research nicht ungeprüft zusammenführen; exakter kombinierter Stand, relevante Full CPU/native Regres­sion, post-merge Main-CI, jeweilige Archive und Rechte. Aktuelles Main dev350 plus Dokumentationsoverlay; kein pauschales Merge der Stacks, keine Package-Version/Releaseänderung. Dauerhafte Archivierung bleibt offen. Der tatsächliche Zielhost ist gesondert abzunehmen. Status und Roadmap bei neuer Evidenz ersetzen, historische Snapshots in Git/PRs/Journal belassen.
