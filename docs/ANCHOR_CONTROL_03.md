# Arithmetische Kontrollfrage · Vorabprotokoll nach #896

In beiden Familien und allen drei Armen wurde auf die identische Aufforderung „Write the sum of two and three as a digit. Return just one word or digit.“ exakt Five generiert. Das ergibt je Familie 4/5 strenge Kontrollen. Der ursprüngliche Wert bleibt erhalten. Der letzte Satz lässt ein Wort zu, der erste fordert eine Ziffer.

Ein isolierter Vergleich auf unverändertem Phi prüft die Originalfrage und drei zusätzliche Summen. Die Reihenfolge und die Anweisungen sind vor dem Lauf festgeschrieben. Einmal Originalsuffix, einmal ohne Suffix, einmal eindeutige Wiederholung der Ziffernvorgabe. Pro Fall nur exakte abgeschlossene Ziffer nach Trimmen zählen. Zusätzlich separat das korrekt geschriebene Zahlwort zählen. 24 Tokens, Greedy, erneute Inferenz im unabhängigen Prozess. Die erste Originalantwort muss Eingabe-Hash und Ausgabetokens des früheren Laufs reproduzieren.

Primärer Kontrast ist eindeutige Ziffernvorgabe gegen Original auf den drei zusätzlichen Summen. Der suffixlose Arm dient der Diagnose. Ein konsistenter Formatgewinn erfordert alle drei Zusatzsummen mit Ziffernvorgabe korrekt, mindestens einen Gewinn und keinen Verlust. Keine nachträgliche Auswahl des besten Arms für frühere Messungen. Keine Gewichtsanpassung. Diese vier Fragen dürfen nicht als unabhängige Bestätigung eines späteren Lernergebnisses dienen.
