# PT11EX2 · Unveränderten Verbund erneut lesen

Ausgangspunkt ist der lokale [EX-Stand](PT11EX_RESULTS.md) über 120ec81e. Der EX-Lauf belegt wachsende Wiederholungskosten bei festem aktivem Umfang. Hypothese ist, dass ein einzelner prozesslokaler, begrenzter Eintrag den Median unveränderter Lesezugriffe nach 128 zusätzlichen Übergängen mindestens halbiert. Gegenhypothese ist, dass Transaktion, vollständige Byteprüfung, Ausgabe und Abgleich der Arbeitskopie dafür zu teuer bleiben.

## Vertrag

Die SQLite-Datenbank bleibt einzige Autorität. EX prüft nach Start, geänderter Kettenspitze, geänderten Rohbytes und Rücksetzung wieder den vollständigen Verlauf. Bei veränderter Konfiguration greift die bisherige Planprüfung. Jede Leseoperation nutzt dieselbe Transaktionsgrenze und dieselbe sichere Arbeitskopie-Synchronisierung wie ER. Keine Übernahme aus der Arbeitskopie, keine zusätzlichen Schreibrechte, keine Änderung an den fachlichen Regeln. Treffer liefern denselben vollständigen Zustand einschließlich Rollen, Sperren, Revision, offener Auswahl und tatsächlicher Reparaturwirkung. Ein abweichendes Ergebnis oder übergangener Widerruf verwirft den Versuch.

## Vergleich vor Messbeginn

- Wie EX ein aktiver Beleg und 8, 32, 128 weitere Übergänge durch Ersetzungen. Je Länge fünf gemessene Wiederholungen nach einem Warmlauf. Median und Spannweite getrennt für normales EX-Lesen, ausdrücklich geleerten Eintrag, unveränderte Folgezugriffe und erste Zugriffe nach externen Änderungen. Normales EX-Lesen derselben geänderten Revision als Referenz. Zeit der Schreibtransaktion ausschließen. Zeitwerte auf stderr, nachvollziehbare Pfad- und Ergebnisbelege auf stdout.
- Auch offene Auswahl, Altantworten, geänderte und übernommene Sperren, konkurrierende Schreiber, Rücknahme, Quellenwechsel, Neustart, Verfälschung von SQLite-Daten, Sitzungseintrag und Arbeitskopie prüfen. Direkte EX-Wiedergaben zählen und eine andere Hash-Reihenfolge verwenden. Speichergrenze mit einem absichtlich zu knappen Limit prüfen.
- Lokaler Forschungsversuch mit künstlichen Meldungen. Keine Aktivierung im normalen EX-Pfad, keine automatische Wiederherstellung aus unbestätigten Dateien. Neustart und Änderungskosten können weiterhin mit der gesamten Historie wachsen.
