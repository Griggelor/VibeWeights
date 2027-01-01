"""Build the two-state offline comparison, then exercise the unpacked console."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

import study
import follow

HERE = study.HERE
NAME = 'VibeWeights-PT12G.zip'


def utf8(path):
    return Path(path).read_text('utf8').encode()


def build(path):
    labels,_,old,extra,unseen = study.course()
    base = study.read('base',labels)
    first,previous,initial = study.detach({k:base[k].answer for k in old},old+extra+unseen)
    results = json.loads((HERE/'results.json').read_bytes())
    if first!=results['hosts']['base']['start']:
        raise ValueError('initial weights mismatch')
    ins = study.read('instruct',labels)
    def judge(o):
        if o.key not in probes:
            raise ValueError('wrong probe')
        return study.ok(labels,o.key,o.answer)
    probes = study.course()[1]
    replies,_ = study.transfer(base,ins,previous,old,extra,probes,judge,'latent')
    (path/'base-to-instruct.vw').write_bytes(study.train(replies))
    run = follow.follow(path,'retry-instruct')['plans']['active']
    final = (path/'retry-instruct-active.vw').read_bytes()
    if json.loads(json.dumps(run))!=json.loads((HERE/'retry-instruct-result.json').read_bytes())['plans']['active']:
        raise ValueError('final weights mismatch')
    scores = run['methods']['latent']['all']
    instructions = f"""VibeWeights PT12G · Abgekoppelter Versuchsschüler

ZIP vollständig entpacken. Python 3.12 mit Standardbibliothek genügt.
Windows per Start.cmd oder im entpackten Ordner auf allen Systemen
python -I -S -B -X utf8 console12.py

Links stehen die Antworten nach den ersten 72 Fragen an Qwen3-0.6B-Base.
Rechts steht der Stand nach dem Wechsel zu Qwen3-0.6B und den Rückfragen.
Die 126 Übungsfragen ergeben rechts {scores['right']} richtige, {scores['wrong']} falsche
und {scores['silent']} fehlende Antworten. Weitere 18 Fragen wurden nie unterrichtet.
Die Eingabeformen in Fragen.txt sind Beispiele für den eingebauten Parser.
Ein Fragezeichen bedeutet unbekannter Schlüssel oder unbekannte Frageform.
Die Bearbeitung erfolgt lokal ohne Installation von Modellen oder Zusatzmodulen.

Dieser Versuch speichert auch Fehler der Wirte. Kein Nachschlagewerk.
Die beiden .vw-Dateien sind gelernte Matrizen. Die Konsole benötigt weder
Fragen.txt noch eine Lösungsdatei. Sie nimmt keine Trainingsänderungen vor.
Einzelabfrage mit einem der beiden Stände
python -I -S -B symbiont12.py nachher.vw capital Canada

Versuch und Reproduktion
https://github.com/Griggelor/VibeWeights/blob/research/pt11bo-inquiry/docs/PT12_RESULTS.md
"""
    templates = dict(capital='Hauptstadt von {}?',symbol='Symbol für {}?',german='{} auf Deutsch?')
    questions = [templates[d].format(q) for d,q in sorted(old+extra+unseen)]
    start = """@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  python -I -S -B -X utf8 console12.py
) else (
  py -3 -I -S -B -X utf8 console12.py
)
pause
"""
    files = {'vorher.vw':initial,'nachher.vw':final,'Start.cmd':start.replace('\n','\r\n').encode(),
             'console12.py':utf8(HERE/'console12.py'),'symbiont12.py':utf8(study.student.__file__),
             'Anleitung.txt':instructions.encode(),'Fragen.txt':('\n'.join(questions)+'\n').encode(),
             'LICENSE':utf8(HERE.parents[3]/'LICENSE')}
    with zipfile.ZipFile(NAME,'w') as archive:
        for name,data in files.items():
            entry = zipfile.ZipInfo(name)
            entry.create_system = 3
            archive.writestr(entry,data)
    work = path/'Offline Test'
    with zipfile.ZipFile(NAME) as archive:
        archive.extractall(work)
    (work/'Fragen.txt').unlink()
    proc = subprocess.run([sys.executable,'-I','-S','-B','-X','utf8','console12.py'],
        cwd=work,input='\n'.join(questions)+'\n\n',encoding='utf8',capture_output=True,check=True,timeout=60)
    lines = [line[2:] for line in proc.stdout.splitlines() if line.startswith('> ') and line[2:]]
    current = study.cold(final,old+extra+unseen)
    expected = [(previous[k] or '?')+'  |  '+(current[k] or '?') for k in sorted(old+extra+unseen)]
    if lines!=expected:
        raise ArithmeticError('console mismatch')
    print(NAME,sha256(Path(NAME).read_bytes()).hexdigest(),len(lines),'pairs')


if __name__=='__main__':
    with tempfile.TemporaryDirectory() as root:
        build(Path(root))
