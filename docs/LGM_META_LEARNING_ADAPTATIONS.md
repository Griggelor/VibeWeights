# LGM — lernfähige lokale Lernoperatoren

Stand 17.12.2026. Nutzerauftrag: Forschungsstrang in Roadmap aufnehmen und dokumentieren. Keine Implementierungs-, Produktions- oder Architekturfreigabe.

## Externe Motivation und Evidenzgrenze

[Meta-Learning Adaptations for Pretrained Language Models, arXiv:2612.23287](https://arxiv.org/abs/2612.23287). Vorläufige Auswertung des Abstracts im vorangegangenen Research-Review: Experience Updater (7.9M Parameter), aus einzelnen Beispielen vorhergesagte Änderungen einer eingefrorenen LM-Schicht, Ridge-basierte Kombination. Berichtete 53 Klassifikationsaufgaben mit 32 Beispielen: 74.9% Updater, 70.2% ICL, 77.8% linearer Klassifikator; berichtetes 95%-Intervall des ICL-Vorteils 0.8–8.7 Prozentpunkte. Negative private Klassifikationsresultate bei Standard-Update-Stärke ebenfalls beachten. Diese Angaben sind vorläufige Abstract-Readback-Angaben, keine unabhängige Replikation. Volltext, Versionspin, genaue Architektur, Datensplits, Code und Lizenz noch offen. Keine Übernahme von Fremdcode oder privaten Daten. Klassifikation ist kein Nachweis freier semantischer Akquisition.

## Eigener Forschungsentwurf (nicht Paper-Replikation)

LGM ist ein optionaler expertenlokaler Lerngenerator. Er schlägt Änderungen vor, nicht Antworten, Expertenauswahl oder Freigaben. Autorisierte lokale Erfahrung -> Lernoperator -> kompatible Update-Richtungen (optional ESA) -> funktionale Driftprüfung (optional FSA) -> unveränderlicher Parent plus rekonstruierbarer Kandidat -> unabhängige Kompetenz/Retention/Cold-Prüfung. Kein zentraler Router, keine obligatorische globale Lerninstanz, keine globale Fitness. Offene Geburt bleibt unabhängig von späterer Bewährung.

Für eine feste kleine Richtungsbasis D, delta W = D c, Praxis-Design A und Ziel b: min ||Ac-b||² + lambda ||c||² + mu c^T G_F c. A und b sind erst zu definierende lokale linearisierte Lernbedingungen, nicht automatisch die Update-Vorhersagen des Papers. G_F ist eine PSD-Gram-Matrix auf denselben Richtungen und geschützten Kalibrationspräfixen. lambda>0, mu>=0. Löse (A^T A + lambda I + mu G_F)c=A^T b ohne explizite Inverse; unabhängige augmentierte least-squares Referenz, Konditionierung, Residuen und finite Werte prüfen. Fisher-Strafe ist lokale quadratische Approximation, kein globaler KL- oder Retentionsbeweis. Bei nichtorthogonaler Basis ist Koeffizientennorm nicht Gewichtsänderungsnorm; tatsächliche Materialnorm und BF16-Rundung separat prüfen. Keine Bestrafung erwünschter Lernänderung durch ungeeignete Kalibration.

## Stufen und Exit

| Stufe | Priorität / Voraussetzung | Abnahme |
|---|---|---|
| LGM-0 | P1, unabhängig | FP64 Ridge-Referenz, analytische und unabhängige least-squares Tests, rank-defiziente/ill-konditionierte Fälle, Nullziel, ungültige Eingaben, reproduzierbare CPU-Berichte. Nur synthetisch. |
| LGM-1 | P1, LGM-0 und FSA-0 PR858 | PSD Fisher-Gram, signed cross terms, mu=0 Regression, Drift/Fit-Pareto, matched tatsächliche Displacement-Kontrollen, keine allgemeine Überlegenheitsbehauptung. |
| LGM-2 | P2, P0-B/ESA2m PR860 und FSA1 PR862 native Originale geprüft, LGM-1 | Native Phi auf frischer explizit freigegebener Kohorte; Adam, Ridge, Fisher-Ridge, no-update, matched Praxisexposition/Rang/Layer und separate Compute-Kosten. Hyperparameter nur Development; Kalibration getrennt; finaler Holdout einmalig. |
| LGM-3 | P2, LGM-2 belastbar und Paper/Code/Lizenz geprüft | Kleines trainierbares Update-Netz, unabhängige Meta-Train/Dev/Test-Aufgabenfamilien, Vergleich gegen nicht gelernte Operatoren; Meta-Train-Kosten und Speicher messen. |
| LGM-4 | P2, LGM-3 | Unbekannte Aufgaben/Scopes, freie Generation inklusive EOS, Gegenbeispiele, Unknown, Retention und Quellenentzug; keine Klassifikationsproxy-Abnahme. |
| LGM-5 | P3, LGM-4 | Optionale lokale vererbbare Operatoren, immutable Parent, explizite Lineage, unabhängige Rekonstruktion, Mutation/Rekombination, Rechte und reversible Archivierung. |
| LGM-6 | P3, LGM-5 | Mehrere Generationen, matched Ressourcen, kausaler kollektiver Nutzen, seltene Kompetenz und Retention; keine zentrale Fitness oder erzwungene Operatorwahl. |

## Unveränderte Grenzen

P0-A–E bleiben kritischer Pfad. ESA2n PR861 ist nur Protokollfreeze, fit-blocked; kein Zugriff auf finalen Holdout zur Auswahl. Bestehendes ESA-Quellgate unverändert (Parent <=1/4, Child >=3/4, >=2 paired wins, zero paired loss, 5/5 controls), unabhängige Cold, zwei Familien und explizite Materialrechte vor Pooling. Keine historischen privaten Quellen, keine Kombination unqualifizierter Quellen, keine automatische Admission. Synthetische Richtungen sind keine qualifizierten Quellen. Native Messung muss tatsächliche BF16 Materialisierung, full-vocab KL, freie Antworten, Ressourcen inklusive Kalibration und Meta-Training, negative Originale und Rechte dokumentieren. Integration nur auf exakt kombiniertem Base mit CI; PR864 Abhängigkeitskarte berücksichtigen. Kein Main-Merge.

Nächster sinnvoller Schritt: LGM-0/1 kleine separate mathematische PRs, parallel zu P0, ohne zusätzliche teure native Fits; danach native Originale prüfen und LGM-2 erst prospektiv einfrieren. Diese Datei ist Planung, kein implementierter Operator.
