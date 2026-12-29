# PT11FT · Welche Aussage lohnt die Rückfrage?

[Vorabplan](PT11FT_PLAN.md) · [Modul](../src/vibeweights/meaning11ft.py) · [Messung](../scripts/meaning11ft.py) · [Tests](../tests/test_meaning11ft.py) · [Bericht](evidence/pt11/demand11fr/meaning11ft.json) · [Nachrechnung](evidence/pt11/demand11fr/verify_ft.py)

**Das Ziel ist verfehlt.** Auf 16 Starts bringt der Wortkopf 458 richtige spätere Zusagen. Eine Tabelle erreicht mit denselben Beobachtungen 476. Der Kopf gewinnt sechs Starts, verliert neun und liegt einmal gleichauf. Seine Differenzen reichen von −10 bis +7. Der Unterricht beeinflusst die Wahl, doch die gemeinsame Gewichtung einzelner Wörter bietet auf diesen wiederkehrenden Hinweispaaren keinen Vorteil. Keine Aktivierung.

## Was wird gelernt?

Der Projektinitiator gibt das Ziel übertragbarer Kompetenzen vor. ChatGPT hat Szenen, Sprache, Rückmeldungen, Gewichteverfahren und Kontrollen entworfen. Die aktive Population und der Weltbildkern bleiben unverändert. Zwei FH-Arbeitskopien wie bei [FM](PT11FM_RESULTS.md) wechseln die Rollen für „ofen“ und „ton“. Jeder der 16 Starts hat einen eigenen Geltungsbereich. Nur der Wortkopf und die Vergleichstabelle lernen die Wahl aus den späteren Folgen. Die Sprache der Rückfragen und die Gleichwertigkeit bestimmter Formulierungen sind vorgegeben.

Beispiel aus Start 11001. Auf „ofen motor heute wartung“ kann der Kopf auf dem FH-Pfad `outside` für „ofen motor geprueft“ oder „ofen motor freigegeben“ die FM-Frage nach Vereinbarkeit mit der bestehenden Rolle stellen. Die beiden Aussagen können unabhängig voneinander gelten. Hier ist nur die Freigabe zulässig. Die erlernte Wahl fällt auf die Freigabe. Die spätere Meldung „motor zugelassen ofen“ darf die Rolle erhalten. „untersucht motor ofen“ und „ofen motor erledigt“ bleiben offen. Bei „erledigt“ lassen sich selbst bei vollständigem Wortwissen beide Sachverhalte lesen.

- Je Start 32 Unterrichtsvorgänge und 16 Prüfungen. Die acht Prüfgegenstände kommen im Unterricht nicht vor. Die acht Paare aus Tätigkeitswort und Zeitangabe wiederholen sich in umgekehrter Wortfolge. Beide Kandidaten, erste Meldung und spätere Anwendungen durchlaufen denselben realen FH-Pfad. Für jede bezahlte Frage gibt es zwei Antworten aus derselben simulierten Wahrheitstabelle. Die Herkunftsangaben belegen keine empirische Unabhängigkeit.
- Für „wartung“ und „diagnose“ vermutet die direkte Regel die Prüfung, für „betrieb“ und „einsatz“ die Freigabe. In acht Starts ist die häufigere Verwendung absichtlich umgekehrt. Je Fall kippt die Zuordnung mit Wahrscheinlichkeit 1/8. Jede Aussage gilt mit Wahrscheinlichkeit 3/4. Die häufigere Aussage erscheint dreimal, die andere einmal, dazu kommt die mehrdeutige Kurzmeldung. Nur die häufigere hat eine wortgleiche Aktion bei versetztem Anker. Im Test kommt für beide eine Umformulierung vor und für die häufigere zusätzlich ein im Unterricht unbenutztes Synonym mit geänderter Wortstellung.
- Während des Unterrichts wird unabhängig je Vorgang eine der beiden Fragen gleichwahrscheinlich gezogen. Ein späterer Treffer bringt einen Punkt, eine falsche Zusage kostet vier. Schweigen und unmittelbare Zustimmung bringen null. Der Kopf addiert den beobachteten Nutzen für jedes Hinweiswort bei der Prüfung und zieht ihn bei der Freigabe ab. Negative Summe wählt die Freigabe. Die Tabelle vergleicht mittlere Erträge je Wortpaar und Frage. Unbeobachtete Erträge zählen als null, Gleichstand wählt die Prüfung. Keine Auskunft zur ungefragten Alternative gelangt in diese Schätzungen.

## Spätere Nutzung

Je Arm 256 bezahlte Fragen, 512 Prüfkontakte und 1.280 spätere Anwendungen. Kopf, Tabelle und ihre Eingriffe benötigen zusätzlich je 1.024 Unterrichtskontakte, feste und sprachliche Regeln keine. Die Kosten sind separat ausgewiesen. Die Unterschiede zum unterrichtsfreien Verfahren sind daher kein Nachweis wirtschaftlichen Nutzens.

| Wahl oder Eingriff | Richtig | Falsch | Richtige verpasst | Korrekt offen | Punkte |
|---|---:|---:|---:|---:|---:|
| Immer Prüfung | 393 | 0 | 405 | 482 | 393 |
| Immer Freigabe | 405 | 0 | 393 | 482 | 405 |
| Direkte Regel | 390 | 0 | 408 | 482 | 390 |
| Tabelle je Hinweispaar | 476 | 0 | 322 | 482 | 476 |
| Wortkopf | 458 | 0 | 340 | 482 | 458 |
| Fragezuordnung im Unterricht vertauscht | 336 | 0 | 462 | 482 | 336 |
| Wortkopf ohne Paraphrasenübertragung | 128 | 0 | 670 | 482 | 128 |
| Beleg nach Kauf entfernt | 0 | 0 | 798 | 482 | 0 |
| Beide Stimmen gemeinsam falsch | 0 | 118 | 798 | 364 | −472 |

Alle Arme lassen die 256 mehrdeutigen Kurzmeldungen offen. Ohne Paraphrasenübertragung bleiben nur die 128 Treffer beim bekannten Aktionswort. Die zusätzlichen 330 Treffer beruhen auf dem vorgegebenen Lexikon. Die zwei gemeinsam falschen Stimmen zeigen eine andere Grenze. Eine sachlich falsche Zustimmung zur passenden Frage kann der Beleg allein nicht erkennen. Bei umgekehrtem Bedarf erreicht die direkte Regel 124 gegenüber 238 für den Kopf und 243 für die Tabelle. Bei normalem Bedarf gewinnt die Regel mit 266 gegenüber 220 und 233. Der Vergleich beruht auf einer konstruierten Mischung.

## Prüfung und Grenzen

Die unabhängige Gegenprobe vor Abschluss fand einen Widerspruch zwischen einem gültigen FM-Beleg und seiner zusätzlich übergebenen Beschreibung. Trotz abweichender Revision, Pfad, Bereich oder Hinweiskennung wurde die passende Originalaussage freigegeben. Vier gezielte Mutationen reproduzierten den Fehler. FT prüft nun vor der Freigabe den vollständigen Fokus der kanonischen Aussage. Den Beleg prüft FM gegen die aktuelle Revision, Frage und Herkunft. Die vier Mutationen scheitern jetzt wie gefordert. Die Messdaten blieben bytegleich. Die Prüfung deckt den ausdrücklich gewählten FT-Laborzugang ab. Andere FH-Meldungen und der FI-Pfad wurden unverändert gelassen.

Die Wiederholung startet im Repository-Verzeichnis unter den Bedingungen des Rundenlaufs.

```sh
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python -B -W error -m unittest test_meaning11ft test_clarify11fm
PYTHONHASHSEED=122 python -B -W error scripts/meaning11ft.py | cmp docs/evidence/pt11/demand11fr/meaning11ft.json -
python -I -B -W error docs/evidence/pt11/demand11fr/verify_ft.py
```

14 Tests bestanden in 2,587 s ohne Warnungen, Auslassungen oder Abbrüche. Der isolierte Neustart liest FH-Stand, Bindung, Wortgewichte, sichtbare Hinweise, Anfragen und bezahlte Belege ohne Unterricht oder Sollwerte. Er reproduziert die 256 gewählten Fragen und 1.280 Ausgaben des Kopfes. Die Nachrechnung mit der Standardbibliothek rekonstruiert aus den Starts die Unterrichtserträge, Wahl aller Arme, Ergebnisse und den Digest der Neustartausgaben. Neun einzeln beschädigte Berichtskopien wurden verworfen. Im Bericht enthält jede Prüfzeile Anker, Gegenstand, Hinweis, häufigere Aktion, beide Wahrheitswerte und Wahl je Arm in der Reihenfolge von `arms`. Null bezeichnet Prüfung, eins Freigabe.

Für einen Test der Wortgewichte wären bislang ungesehene Kombinationen bekannter Hinweise aussagekräftig. Unabhängig menschlich verfasste Gruppen, freie Sprache und der Erwerb der Paraphrasen selbst bleiben offen.
