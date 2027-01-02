"""Offline test of anonymous heads. No optional numerical imports."""
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from vibeweights import growth12 as g,head12 as h


def pack(bank):
    return g.encode(dict(version=1,heads=bank,checksum=g.digest(bank)))


def unpack(raw):
    obj = json.loads(raw)
    if type(obj) is not dict:
        raise ValueError('bad format')
    bank = obj.get('heads')
    if (type(bank) is not list or len(bank)!=20 or pack(bank)!=raw or
            any(type(pair) is not list or len(pair)!=2 or not all(map(h.valid,pair)) for pair in bank)):
        raise ValueError('invalid bank')
    return bank


def number(s):
    if not s.isascii() or not s.isdigit() or not 1<=int(s)<=20:
        raise ValueError('unknown task')
    return int(s)-1


def main():
    try:
        bank = unpack((ROOT/'Wege.json').read_bytes())
        rules = (ROOT/'Aufgaben.txt').read_text('utf8').splitlines()
        if len(rules)!=len(bank):
            raise ValueError('invalid rules')
    except (OSError,ValueError,TypeError,RecursionError):
        print('Paket unvollständig oder ungültig.')
        return 1
    print('VibeWeights PT12N60 | 20 Aufgaben | Offline')
    print('regeln | test 6 101010 | demo 6 | korrektur 6 | alt | ende')
    while True:
        try:
            cmd = input('> ').lower().split()
            if cmd==['ende']:
                return 0
            if cmd==['regeln']:
                print(*rules,sep='\n')
            elif cmd==['alt']:
                import wahl
                wahl.main()
                print('Zurück bei den Lernwegen.')
            elif len(cmd)==3 and cmd[0]=='test':
                i = number(cmd[1])
                a,b = (g.infer(head,cmd[2]) for head in bank[i])
                print(rules[i])
                print(f'Nach 8 Urteilen {a} | nach 24 Urteilen {b}')
            elif len(cmd)==2 and cmd[0] in ('demo','korrektur'):
                i = number(cmd[1])
                print(rules[i],flush=True)
                reply = subprocess.run([sys.executable,'-I','-B','-X','utf8','wachsen.py',str(i),cmd[0]],
                        cwd=ROOT,stdin=subprocess.DEVNULL,capture_output=True,timeout=60)
                if reply.returncode:
                    print('Optionaler Unterricht fehlt oder ist ungültig. NumPy und Dateien prüfen.')
                    continue
                result = json.loads(reply.stdout)
                if (not all(h.valid(m) for m in result['heads']) or len(result['heads'])!=2
                        or cmd[0]=='demo' and bank[i]!=result['heads']):
                    raise ValueError('different learning path')
                for message in result['log']:
                    print(message)
                print('Lernlauf beendet. Gespeicherte Köpfe unverändert.')
            else:
                print('Unbekannter Befehl.')
        except (ValueError,TypeError,KeyError,OSError,subprocess.TimeoutExpired):
            print('Ungültige Eingabe oder Unterricht nicht verfügbar.')
        except (EOFError,KeyboardInterrupt):
            return 0


if __name__=='__main__':
    raise SystemExit(main())
