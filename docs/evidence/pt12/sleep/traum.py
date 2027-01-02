"""Private N64 lab. The prediction path needs only a reader and learned masks."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from vibeweights.dream_read import predict


def encode(data):
    return json.dumps(data, sort_keys=True, allow_nan=False, separators=(",", ":")).encode("ascii")


def pack(data):
    return encode(dict(version=1, data=data, checksum=sha256(encode(data)).hexdigest()))


def read(name):
    raw = (ROOT/name).read_bytes()
    obj = json.loads(raw)
    if type(obj) is not dict or 'data' not in obj or pack(obj['data']) != raw:
        raise ValueError('damaged data')
    return obj['data']


def predictions():
    tasks = read('Traeume.json')
    if type(tasks) is not list or len(tasks) != 24:
        raise ValueError('missing task')
    for title, local, imagined, selected in tasks:
        if type(title) is not str or not title.strip() or selected not in (local, imagined):
            raise ValueError('invalid prediction')
        for mask in (local, imagined, selected):
            predict(mask, '000000')
    return tasks


def practice(args):
    print('Berechnung im eigenen Prozess …', flush=True)
    try:
        job = subprocess.run([sys.executable, '-I', '-B', '-X', 'utf8', 'lernen64.py', *args],
            cwd=ROOT, stdin=subprocess.DEVNULL, capture_output=True, timeout=180, check=True)
        result = json.loads(job.stdout)
        if args == ['nacht']:
            if encode(result['learned']) != encode(read('Referenz64.json')):
                print('Abweichung vom Referenzlauf. Keine Freigabe.')
                return
            print('Alle Generationen, Programme und Zähler stimmen mit dem Referenzlauf überein.')
        print(*result['log'], sep='\n')
    except (OSError, ValueError, KeyError, TypeError, RecursionError, subprocess.SubprocessError):
        print('Übung nicht verfügbar. NumPy und Paketdateien prüfen.')


def review_old():
    from vibeweights.dream_revision import review
    item = read('Erinnerung64.json')
    result = review(item['original'],item['observed'])
    print('N63 | Sind in beiden Gruppen gleich viele Schalter aktiv?')
    print('Der frühere Kopf erkennt nur den Fall mit genau einem aktiven Schalter je Gruppe.')
    print('Wirksame Eingänge | ' + ', '.join('ABCDEF'[i] for i in result.axes))
    print('Bereits beobachtete Gegenbeispiele | ' + ', '.join(result.wrong))
    print('Vermutete Korrekturen | ' + ', '.join(result.extrapolated))
    print('Die übrigen Eingänge gelten vorläufig als unerheblich. Keine neuen Urteile.')
    print('Historische Nachprüfung | 26 → 32 von 32. Dieser Fall war bei der Entwicklung bekannt.')


def main():
    try:
        tasks = predictions()
    except (OSError, ValueError, TypeError, RecursionError):
        print('Gespeicherte Vorhersagen fehlen oder sind ungültig.')
        return 1
    print('VibeWeights PT12N64 | Privates Labor | Offline')
    print('A B C D E F | 1 aktiv, 0 aus | 24 Aufgaben')
    print('regeln | test 1 101010 | nacht | luecke | demo 1 (Übungskurs) | alt (N63) | ende')
    while True:
        try:
            cmd = input('> ').lower().split()
            if cmd == ['ende']:
                return 0
            if cmd == ['regeln']:
                for i, row in enumerate(tasks, 1):
                    print(f'{i:2} | {row[0]}')
            elif cmd == ['alt']:
                import einsicht
                einsicht.main()
                print('Zurück zu PT12N64.')
            elif cmd == ['luecke']:
                review_old()
            elif cmd == ['nacht']:
                practice(cmd)
            elif len(cmd) >= 2 and cmd[1] in {str(n) for n in range(1,25)}:
                i = int(cmd[1])-1
                if cmd[0] == 'demo' and len(cmd) == 2:
                    practice(cmd)
                elif cmd[0] == 'test' and len(cmd) == 3:
                    title, *masks = tasks[i]
                    local, offer, final = [predict(m, cmd[2]) for m in masks]
                    print(title)
                    print(f'Lokal nach 24 → {local} | Traum nach 16 → {offer} | Auswahl nach 24 → {final}')
                else:
                    raise ValueError
            else:
                raise ValueError
        except (ValueError, TypeError, OSError, ImportError, KeyError):
            print('Ungültige Eingabe oder Paket unvollständig.')
        except (EOFError, KeyboardInterrupt):
            return 0


if __name__ == '__main__':
    raise SystemExit(main())
