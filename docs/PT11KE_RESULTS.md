# PT11KE · Gemeinsame Zustimmung für den dritten Kandidaten

[Vorabplan](PT11KE_PLAN.md) · [Festlegung](https://github.com/Griggelor/VibeWeights/commit/e26ce038) · [Kopf](../src/vibeweights/consent11ke.py) · [Messlauf](../scripts/consent11ke.py) · [Tests](../tests/test_consent11ke.py) · [Nachrechnung](evidence/pt11/utility11jy/verify_ke.py) · [Auswertung](evidence/pt11/utility11jy/report_ke.py)

**Der Kandidat erreicht das vorab gesetzte Ziel gegen die feste Zweier- und Dreierwahl auf beiden Beständen.** Die einfachere Zustimmung beider Geber ohne jede Unsicherheitsgrenze erzielt allerdings einen bzw. sieben Treffer mehr. Der Zusatznutzen einer gelernten Grenze gegenüber dieser einfacheren Kontrolle ist damit nicht belegt. Keine Aktivierung.

## KE.1–5 · Neue Aufgaben und unveränderte Bestellung

[KB](PT11KB_RESULTS.md) begründet die Frage, ob man die 82 neu verursachten Fehler auf Fashion vermeiden kann, ohne die 83 gleichzeitigen Korrekturen aufzugeben. Sämtliche KB-Ergebnisse gelten für diesen Versuch als Entwicklung. Der neue Vergleich verlangt je externem Bestand nach Revision mehr Treffer als die Zwei- und die Dreierwahl sowie gegen jede mindestens fünf von acht Schulsiege.

[UCI](evidence/pt11/utility11jy/ke.json), Schulen 28024 bis 28031, wiederholt die bekannten 697 Bilder zur Entwicklung. Die Schulen 28032 bis 28039 auf [Fashion-MNIST](evidence/pt11/utility11jy/ke_fashion.json) und 28040 bis 28047 auf [KMNIST](evidence/pt11/utility11jy/ke_kmnist.json) verwenden nur die letzten 100 Testbilder je Klasse nach [Bereinigung](COURSE11JI.md#eingaben-und-unabhängigkeit). Die 8.000 Entscheidungen je Bestand beruhen auf denselben 1.000 Bildern für alle acht Schulen. Für weitere Bestätigungen sind neue Daten erforderlich.

## KE.6–11 · Was der Empfänger lernt

Wie in KB bestimmen 200 eigene Anwendungen nach 30 Startbildern die zehn häufigsten Verwechslungspaare. Beide Geber liefern je zehn Zeilen. Der Gewinner des ersten Duells bleibt die Zweierantwort. Nur wenn das bezahlte Paar zwischen ihm und Platz drei vorliegt und beide Geber unabhängig für den Dritten stimmen, kommt beim Hauptkandidaten ein Wechsel infrage. Darüber entscheidet der Abstand zwischen erstem und drittem lokalen Wert, geteilt durch die Spannweite aller zehn Werte. Kleine Abstände lassen den Dritten zu.

Die fünf Möglichkeiten sind höchstens ein Viertel, die Hälfte, ein Achtel, immer und nie, in dieser Reihenfolge bei Gleichstand. Die Grenzen und der Gleichstand sind vorgegeben. Der Empfänger schreibt sämtliche Optionsantworten vor Kenntnis der 60 Rückmeldungen fest. Die Option mit den meisten Treffern gilt auch nach Revision des Eigenkopfs von 230 auf 290 Bilder. Zwei Kontrollen ohne Zustimmung verwenden dieselbe gewählte Grenze bzw. schätzen die Grenze selbst. Alle teilen exakt dieselben Zeilen und Skalarprodukte.

## KE.12–14 · Treffer, Aufwand und Entzug

| Wahl | Fashion vorher / nachher | KMNIST vorher / nachher |
|---|---:|---:|
| Eigenkopf | 5.724 / 5.804 | 4.028 / 4.118 |
| Zwei | 5.878 / 5.927 | 4.177 / 4.246 |
| Drei | 5.890 / 5.931 | 4.226 / 4.266 |
| Vier | 5.873 / 5.911 | 4.219 / 4.268 |
| Nur Zustimmung | 5.891 / 5.938 | 4.223 / 4.290 |
| Festes Viertel | 5.884 / 5.935 | 4.217 / 4.274 |
| Festes Viertel mit Zustimmung | 5.882 / 5.937 | 4.212 / 4.274 |
| Grenze ohne Zustimmung gelernt | 5.886 / 5.933 | 4.224 / 4.274 |
| Kandidatengrenze ohne Zustimmung | 5.888 / 5.935 | 4.224 / 4.274 |
| **Gelernte Grenze mit Zustimmung** | **5.885 / 5.937** | **4.215 / 4.283** |

Vor Revision bleibt der Kandidat beim Vergleich mit dem Dreier fünf bzw. elf Antworten zurück. Danach bewahrt er auf Fashion 60 richtige Antworten des Zweiers, die der Dreier zerstört hätte, und gibt 54 Korrekturen des Dreiers auf. Auf KMNIST stehen 66 bewahrten Antworten 49 aufgegebene Korrekturen gegenüber. Die Schulbilanz aus Siegen, Niederlagen und Gleichständen gegen den Dreier lautet 6/2/0 bzw. 5/2/1. Gegen den Zweier gewinnt der Kandidat 27 und 72 richtige Antworten bei 17 und 35 neuen Fehlern. Schulbilanz 5/2/1 und 7/1/0. Gegen den Eigenkopf stehen 412 und 343 Korrekturen jeweils 279 und 178 Verlusten gegenüber.

Der Kandidat verändert 80 bzw. 245 Zweierantworten. Beim unbeschränkten Dreier sind es 248 bzw. 473. Mit derselben Grenze, denselben Gewichten und derselben Rechnung, aber ohne Zustimmung, sind es 119 bzw. 363. Die Zustimmung bringt bei festgehaltener Kandidatengrenze zwei bzw. neun zusätzliche Treffer. Gegen das feste Viertel mit Zustimmung verändert die gelernte Grenze den Saldo um null bzw. neun Treffer. Auf Fashion haben sechs Schulen auf den 60 späteren Antworten für alle fünf Möglichkeiten dieselbe Trefferzahl, auf KMNIST drei. Die Hälfte setzt sich auf Fashion einmal und auf KMNIST viermal durch, sonst bleibt das Viertel. Die Wahlregel bei Gleichstand beeinflusst damit viele Entscheidungen.

Bei UCI bleiben 5.016 Treffer nach Revision. Die Zweierwahl erreicht 5.004, die Dreierwahl 5.017. Gegen den Dreier gelingen sechs Rettungen bei sieben aufgegebenen Korrekturen. Die Zustimmung allein erreicht 5.018. Sechs Schulen behalten die erste Grenze von einem Viertel, zwei wählen die Hälfte.

Die beiden Geber verarbeiten zusammen 7.680 Beispieleinsätze je Bestand, 48 je Zeile. Extern kosten Anfragen und Antworten über acht Schulen 128.320 Bytes. Für die Wahl der Grenzen verarbeitet der Empfänger 480 spätere Rückmeldungen. Das sind 14.400 Skalarprodukte und 4.800 Vergleiche mit der Rückmeldung für beide Reihen von Optionen zusammen. Der gemeinsame Messkopf speichert die beiden Einzelangebote, den Eigenkopf und die beiden ausgewählten Grenzen. Er berechnet 30 Werte je Bild statt 20 beim zusammengefassten KB-Kopf. Über acht Schulen sind es 190.872 statt 126.640 Einsatzbytes und 240.000 statt 160.000 Skalarprodukte. Die einfache Dreierwahl benötigt die getrennten Angebote im Einsatz nicht. Die Kosten umfassen keine Laufzeitmessung.

Beim Einzelentzug wird nur aus den verbliebenen Zeilen und denselben eigenen Rückmeldungen neu gewählt. Ein einzelner Geber kann keine doppelte Zustimmung erreichen. Die Kandidatenantwort entspricht dann der Zweierwahl mit diesem Geber. Nach Einzelentzug bleiben 5.871 und 4.198 Treffer. Nach vollständigem Entzug stimmen die Eigenköpfe bytegenau mit dem separaten Neuaufbau überein, mit 5.804 und 4.118 Treffern.

## KE.15–18 · Nachweis und Grenzen

```bash
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
p=docs/evidence/pt11/utility11jy
python -B -W error -m unittest test_consent11ke test_duels11kb test_purchase11jr test_experts11jg test_compact11jn
python -B -O -W error -m unittest test_consent11ke test_duels11kb test_purchase11jr test_experts11jg test_compact11jn
python -B -W error scripts/consent11ke.py > /tmp/ke.json
cmp /tmp/ke.json "$p/ke.json"
python -I -B -W error "$p/verify_ke.py" "$p/ke.json"
python -I -S -B -W error "$p/report_ke.py"
for source in fashion kmnist
do
  python -B -W error scripts/consent11ke.py "$source" > "/tmp/ke_$source.json"
  cmp "/tmp/ke_$source.json" "$p/ke_$source.json"
  python -I -B -W error "$p/verify_ke.py" "/tmp/ke_$source.json" "$source"
done
```

Die Schleife benötigt die Originalverzeichnisse. [Messlauf und Nachrechnung](https://github.com/Griggelor/VibeWeights/actions/runs/53005889955) auf [034959ed](https://github.com/Griggelor/VibeWeights/commit/034959ed7ccc689c10b06ba9b9f071b26ffb74be) für die beiden externen Bestände. Lokal wurden die archivierten Summen ausgewertet. Lokal Linux, Python 3.12.16, NumPy 2.3.5. Beim ersten lokalen Versuch erhielt der isolierte Prozessaufruf die Namen der Zustände anstelle der Pakete. Der Lauf brach vor Ausgabe ab. Nach Korrektur der Übergabe prüft der Ende-zu-Ende-Test alle vier Zustände einschließlich Entzug. Eine zunächst mit neun statt zehn Paaren angelegte Negativprobe scheiterte bereits am Paketformat. Nach Korrektur prüft sie gezielt das Fehlen der relevanten Beziehung.

Neun neue und 41 benachbarte Tests ohne Warnung oder Auslassung in 13,316 s und mit Optimierung in 4,890 s. UCI 42.350 Bytes in 10,247 s, mit Optimierung und Hashstart 97 in 5,127 s bytegleich. Unabhängige Rekonstruktion ab Rohdaten in 1,879 s. Zusätzlich eine synthetische Schule mit 196 Eingängen und 1.000 Prüfbeispielen vollständig rekonstruiert. Die Zeiten sind Einzelbeobachtungen unter wechselnder Last.

Die nächste Bestätigung braucht neues, vorab getrenntes Material. Darauf die Zustimmung allein als einfache Referenz setzen, die getrennte Speicherung der beiden Geber mitbepreisen und den Nutzen der Grenze gegen diese Referenz prüfen. Aus den bisherigen Ergebnissen folgt keine allgemeine Überlegenheit der gelernten Regel.
