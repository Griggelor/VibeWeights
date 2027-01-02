"""Detached inference and optional live query planning on eight fruit tasks."""
from pathlib import Path
import json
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
    if (type(bank) is not list or len(bank)!=8 or pack(bank)!=raw or
            any(type(pair) is not list or len(pair)!=2 or not all(map(h.valid,pair)) for pair in bank)):
        raise ValueError('invalid bank')
    return bank


def main():
    try:
        bank = unpack((ROOT/'Planung.json').read_bytes())
        rules = (ROOT/'Obst.txt').read_text('utf8').splitlines()
        if len(rules)!=len(bank):
            raise ValueError('invalid rules')
    except (OSError,ValueError,TypeError,RecursionError):
        print('Paket unvollständig oder ungültig.')
        return 1
    print('VibeWeights PT12N62 | Acht Obstaufgaben | Offline')
    print('regeln | test 4 101010 | demo 4 | wege | ende')
    while True:
        try:
            cmd = input('> ').lower().split()
            if cmd==['ende']:
                return 0
            if cmd==['regeln']:
                print(*rules,sep='\n')
                continue
            if cmd==['wege']:
                import wege
                wege.main()
                print('Zurück zur Planung.')
                continue
            if len(cmd)<2 or cmd[1] not in tuple('12345678'):
                raise ValueError('invalid task')
            i = int(cmd[1])-1
            if len(cmd)==3 and cmd[0]=='test':
                a,b = (g.infer(head,cmd[2]) for head in bank[i])
                print(rules[i])
                print(f'Gemeinsam {a} | gewichtet {b}')
            elif len(cmd)==2 and cmd[0]=='demo':
                print(rules[i],flush=True)
                reply = subprocess.run([sys.executable,'-I','-B','-X','utf8','vorschlag.py',str(i)],
                        cwd=ROOT,stdin=subprocess.DEVNULL,capture_output=True,timeout=60)
                if reply.returncode:
                    print('Optionaler Unterricht fehlt oder ist ungültig. NumPy und Dateien prüfen.')
                    continue
                result = json.loads(reply.stdout)
                if result['heads']!=bank[i]:
                    raise ValueError('different learning path')
                for message in result['log']:
                    print(message)
                print('Beide Lernwege wiederhergestellt.')
            else:
                print('Unbekannter Befehl.')
        except (ValueError,TypeError,KeyError,OSError,subprocess.TimeoutExpired):
            print('Ungültige Eingabe oder Unterricht nicht verfügbar.')
        except (EOFError,KeyboardInterrupt):
            return 0


if __name__=='__main__':
    raise SystemExit(main())
