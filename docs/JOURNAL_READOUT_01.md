# Journal und eingefrorenes Phi · Vorabprotokoll

Aufbauend auf PERSISTENCE_LAB_01.md. Vier feste Fragen vor und nach Korrektur bzw. Widerruf, jeweils ohne und mit expliziter Wiedergabe des aktiven Journalwerts. Fakten, Journal und Sitzungen sind synthetisch. Die Eingabe ohne Wiedergabe enthält weder Werte noch Antwortliste. Im zweiten Arm formuliert der Host genau den bestätigten Wert als englischen Satz, falls einer existiert. Kein Training, kein Zugriff des Modells auf die Datenbank.

| Frage | Vorher mit Abruf | Nachher mit Abruf |
|---|---|---|
| Fortbewegung blau | boat | bicycle |
| Fortbewegung rot | train | Unknown |
| Getränk blau | tea | tea |
| Fortbewegung grün | Unknown | Unknown |

Ohne Wiedergabe ist überall Unknown das Ziel. Pro Aufruf nur ein abgeschlossenes Wort, Großschreibung ignoriert, keine nachträgliche Satzzeichenbereinigung. 16 Aufrufe, darunter identische Kontrollprompts. Das Modell muss den Wert nach Korrektur wechseln, nach Widerruf auf Unknown wechseln und das Getränk behalten. Ein Erfolg mit Abruf zeigt die Nutzung eines bereitgestellten Satzes. Alle vier Fragen bleiben direkte Abfragen. Dies ist kein Test für induktiven Regeltransfer.

Die Host-Prüfung nutzt vier Prozesse. Die native Prüfung schließt die Datenbank zwischen den Arbeitsschritten, liest die aktive Revision in einem neuen Application-Objekt und führt die ganze Sequenz in einem zweiten Prozess mit erneut geladenem Parent und neuem Journal aus. Voraussetzung für den nächsten Vergleich ist vollständige Übereinstimmung der beiden Berichte. Strenger Basiswert für die folgenden Experimente sind 16 korrekte Antworten und vollständige Host-Kontrollen. Die Abnahme einer parametrischen Variante benötigt zusätzlich bisher unbenutzte Fragen, einen identischen unveränderten Kontrollklon und Nachweise ohne Journal. Keine Gewichtsänderung in diesem Lauf.
