# PT11GF bis GO · Gegenprüfung und technische Grenzen

[Übersicht](COURSE11GF.md) · [Testinventar](evidence/pt11/social11gf/regression.txt) · [Prüfsummen und Stände](evidence/pt11/social11gf/index.json)

Drei parallel arbeitende Agenten bearbeiteten Quellen und Zuständigkeit, teilweise sichtbare Folgen und Unterricht sowie Spezialisten und übertragbare Gewichte. Die Integration verantwortete der Hauptagent mit dem gemeinsamen Haushaltsversuch, der Zusammenführung der Lernpfade, eigenen Gegenproben und der separaten numerischen Wiederholung. Kreuzprüfungen liefen an fremden Implementierungen. Der Ausgangspunkt und die Forschungsprioritäten stammen vom Projektinitiator. Lernziele, simulierte Umgebungen, Auswahlverfahren und Prüfregeln sind Entwurfsentscheidungen. Die protokollierten Gewichte, Ausgaben, Übernahmen und Aufteilungen sind Ergebnisse der Ausführung.

## Was die Tests erkennen

| Bereich | Gezielter Eingriff oder unabhängiger Vergleich | Endzustand |
|---|---|---|
| [GF und GI](../tests/test_guard11gf.py) | Alle zulässigen Käufe bei kleinen Budgets aufzählen, zwei konkurrierende Schreiber mit demselben Ausgangsstand, alte Freigabe nach Rückkehr zum selben Namen | Kaufwert stimmt, genau eine Veröffentlichung, alte Bindung zurückgewiesen |
| [GG](../tests/test_guard11gg.py) | Nach dem letzten Kauf bei der Lieferung des letzten Blocks Erstbelege löschen, Modell ersetzen oder Zähler leeren | Alle drei Eingriffe zuerst unentdeckt, nach abschließender Kontrolle zurückgewiesen |
| [GG2](../tests/test_guard11gg2.py) | Unbekannte Sichtverteilung, ungültige Treffer und Masken, Änderung des Lernhosts vor dessen Ersatz, Sichtwerte gegen alle Treffer | Verdeckte Erfolge erreichen die Auswertung getrennt, nie den Lernkopf. Typ- und Zustandsprüfung vor dem Austausch |
| [GH](../tests/test_guard11gh.py) | Nach einem Entzug Revision null rekonstruieren, Quellen gleicher Herkunft vervielfältigen, Entzug und eigenes Lernen vertauschen | Unmögliche Revision jetzt abgewiesen. Die verbleibenden Gewichte stimmen mit dem Gegenverlauf überein |
| [GJ](../tests/test_branches11gj.py) | Zuständigkeit einzeln ändern und Effekt gegen gemeinsame Rechnung prüfen, Rückmeldung vertauschen | Bei weiteren 192 einzeln nachgerechneten Änderungen keine abweichende Differenz. Unpassende Rückmeldung verworfen |
| [GK](../tests/test_guard11gk.py) | Einzelne Richtungsumkehr von Hand bewerten, FT-Anwendung ohne Wiederverwendung und Unterrichtsfolge vergleichen | Gleiche Erträge und nur bezahlte frühere Rückmeldungen sichtbar |
| [GL](../tests/test_adapt11gl.py) und [GN](../tests/test_adapt11gn.py) | Zeitliche Freigabe von Beobachtungen, verkürzte oder veränderliche Statistikblöcke, fehlende Beispiele | Verspätete Lehre getrennt von Prüfantworten. GN akzeptiert nur vollständige, typgerechte Blöcke |
| [GM](../tests/test_fused11gm.py) | Fremde Lieferung, falsche Revision, Überlagerung von Zuständigkeiten und Entzüge, erneute Anwendung nur mit Standardbibliothek | Keine Spender zur Anwendung geladen. Rücknahme benötigt den Verwaltungsstand und die verlässliche Bestätigung des Hosts |
| [GO](../tests/test_guard11go.py) | Doppelte Tätigkeiten, falsche Datentypen im gemeinsamen und einzelnen Neustart, defekter letzter Kopf, Lieferanten ohne gemeinsam genutzte Auswertung | Keine stille Überschreibung, keine Anwendung eines teilweise ungültigen Satzes, unabhängige Lieferungen identisch |

In GO erlaubte gewöhnliche numerische Gleichheit auch Wahrheitswerte anstelle von ganzzahligen Entscheidungen. Bei GH, GJ und GM wurde die verwandte Fehlerklasse durch den Austausch von Zahlen gegen Wahrheits- und Gleitkommawerte an sechs Stellen reproduziert. Der bereits gestartete lokale Lauf lud die neuen Prüfungen vor der Reparatur. Die Wiederherstellung vergleicht jetzt zusätzlich die kanonische Darstellung. GO prüft vor der ersten Anwendung alle acht Aktionen pro Weg. Der Abschlusslauf wurde in einem neuen Prozess mit festgehaltenen Quelldateien gestartet. Die [Anwendungsprüfung](../tests/test_cross11go.py) zeigt außerdem den Unterschied zwischen einer einzigen, für Widerspruch gesperrten Richtung und dem gemeinsamen Merkmalsraum.

## Was offen bleibt

- Eine gemeinsame Herkunft ist eine Information des Hosts. Ein Paar tatsächlich verschiedener, aber korrelierter Quellen kann dieselbe falsche Regel weitergeben. Der Zugewinn der Gruppierung in GH kippt nach Entfernen der beiden stärksten Startvorteile.
- Die Verläufe in GI überstehen die geprüften harten Prozessabbrüche. Ein vollständiger Rückgriff auf eine alte Datenbank samt Hostbestätigung, ein Stromausfall oder ein defektes Speichermedium waren keine Versuchsbedingungen. Der Aufwand der vollständigen Ereignisprüfung wächst mit dem Journal.
- Die Ausrichtung der Koeffizienten nutzt gemeinsame Koordinaten. Vollständig eigenständige Semantik, automatische Übersetzung fremder Architekturen oder Import realer Cale-Gewichte lassen sich daraus nicht ableiten. Kein neues Cale-Experiment. Keine verdeckte Änderung der Populationsregeln.
- Gleiche Budgets betreffen die jeweils bezeichnete Entscheidung. Geteilter Unterricht der Spender, tatsächlich ausgeführte Lehrkontakte, vom Simulator wiederverwendete identische Ergebnisse und Kosten zur Anwendung sind zu unterscheiden. Die Zeitwerte der Prüfläufe stehen unter wechselnder Parallellast. Sie sind kein Geschwindigkeitsvergleich.
- Die Archivprüfung kontrolliert die aufgeführten Messdateien und die lokale Testliste. Bei GG rekonstruiert sie Beträge und Vergleiche aus den Zeilen. Der Nachbau startet zusätzlich sämtliche Lerner und Anwendungen. Eine gemeinsame fehlerhafte Modellannahme kann durch Reproduzierbarkeit allein nicht ausgeschlossen werden.
