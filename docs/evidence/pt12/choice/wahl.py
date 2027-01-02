"""Portable inference. No numerical library, teacher, examiner or training needed."""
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
    data = json.loads(raw)
    if type(data) is not dict:
        raise ValueError('bad file')
    bank = data.get('heads')
    if (type(bank) is not list or len(bank)!=16 or any(not h.valid(x) for x in bank)
            or pack(bank)!=raw):
        raise ValueError('invalid bank')
    return bank


def index(text):
    if not text.isascii() or not text.isdigit() or not 1<=int(text)<=16:
        raise ValueError('number from 1 to 16 required')
    return int(text)-1


def main():
    try:
        shipped = unpack((ROOT/'Schueler.json').read_bytes())
        revised = unpack((ROOT/'Nachpruefung.json').read_bytes())
        titles = (ROOT/'Regeln.txt').read_text('utf8').splitlines()
        if len(titles)!=16:
            raise ValueError('missing task')
    except (OSError,ValueError,TypeError,RecursionError):
        print('Paket unvollständig oder ungültig.')
        return 1
    bank = list(shipped)
    print('VibeWeights PT12N50 | 16 Aufgaben | Offline')
    print('regeln | test 1 101010 | demo 1 | lernen 1 | original | rechenlabor | ende')
    print('Ja = 1, nein = 0. Die nachgeprüfte Alternative wird getrennt angezeigt.')
    while True:
        try:
            cmd = input('> ').lower().split()
            if cmd==['ende']:
                return 0
            if cmd==['regeln']:
                print(*titles,sep='\n')
            elif cmd==['original']:
                bank = list(shipped)
                print('Ursprüngliche Köpfe aktiv.')
            elif cmd==['rechenlabor']:
                import duell
                duell.main()
                print('Zurück im Wirtslabor.')
            elif len(cmd)==3 and cmd[0]=='test':
                i = index(cmd[1])
                y = g.infer(bank[i],cmd[2])
                alt = g.infer(revised[i],cmd[2])
                print(titles[i])
                print(f'Schüler {y} | Nachprüfung {alt}')
            elif len(cmd)==2 and cmd[0] in ('demo','lernen'):
                i = index(cmd[1])
                print(titles[i],flush=True)
                if not (ROOT/'unterricht.py').exists():
                    print('Optionaler Unterricht fehlt.')
                    continue
                # A child process reading stdin would compete for buffered lines.
                # Ask it for the next prompt using the supplied prefix instead.
                replies = []
                while True:
                    p = subprocess.run([sys.executable,'-I','-B','-X','utf8','unterricht.py',
                                        cmd[0],str(i),''.join(replies)],cwd=ROOT,
                                       stdin=subprocess.DEVNULL,capture_output=True,timeout=30)
                    if p.returncode:
                        print('Unterricht nicht verfügbar. Dateien und NumPy prüfen.')
                        break
                    result = json.loads(p.stdout)
                    if 'question' in result:
                        bit = input('Ergebnis für '+result['question']+' (0/1 oder abbruch)? ').strip()
                        if bit not in ('0','1'):
                            print('Abgebrochen. Stand bleibt erhalten.')
                            break
                        replies.append(bit)
                        continue
                    if not h.valid(result['head']) or cmd[0]=='demo' and result['head']!=shipped[i]:
                        print('Abweichender Lernstand. Stand bleibt erhalten.')
                        break
                    for message in result['messages']:
                        print(message)
                    bank[i] = result['head']
                    print('Gelernter Kopf für diese Sitzung aktiv.')
                    break
            else:
                print('Unbekannter Befehl.')
        except (ValueError,TypeError,KeyError,OSError,subprocess.TimeoutExpired):
            print('Ungültige Eingabe oder Unterricht nicht verfügbar.')
        except (EOFError,KeyboardInterrupt):
            return 0


if __name__=='__main__':
    raise SystemExit(main())
