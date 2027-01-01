"""Interactive demo. Only Python's standard library and local student weights."""
from pathlib import Path
import runpy
import sys

home = Path(__file__).resolve().parent
reader = runpy.run_path(str(home/'symbiont12.py'))
packets = [(home/f).read_bytes() for f in ('vorher.vw','nachher.vw')]
print('VibeWeights | Qwen3 ist abgekoppelt. Versuchsdaten enthalten Fehler.')
print('Links vor dem Wirtswechsel, rechts nach dem Lernen. ? steht für keine Antwort.')
print('Hauptstadt von Canada?  |  Symbol für copper?  |  kitchen auf Deutsch?')
print('Englische Begriffe aus Fragen.txt verwenden. Leere Eingabe beendet den Test.')
while True:
    try:
        question = input('> ').strip()
    except EOFError:
        break
    if not question:
        break
    print('  |  '.join(reader['ask'](p,question) or '?' for p in packets))
