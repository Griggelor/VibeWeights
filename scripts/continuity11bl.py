"""Replay in a real Studio and a fresh interpreter. No personal files or credentials."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time

from studio11ay import Studio, ROOT
from vibeweights.continuity11bl import BASE, ROOT_TOKEN, check_row
from vibeweights.campus11au import seal


def action(app, op, **args):
    return app.handle(dict(op=op, current=app.current, **args))


def lab(app, text, reader='questions'):
    return action(app,'chat',reader=reader,text=text)


def blocked(app):
    for reader in ('questions','lab','practice'):
        try:
            lab(app,'Messnotiz X Plus 10 % | 1 0 0', reader)
        except ValueError as exc:
            if 'BB-Messlabor' not in str(exc):
                raise
        else:
            raise RuntimeError('Unverified route')
    if app.state()['lab'] or app.state()['questions']:
        raise RuntimeError('Incorrect capability advertisement')


def certify(app):
    blocked(app)
    q = action(app,'qualify')['qualification']
    check_row(app.row, app.model)
    if q['anchor'] != ROOT_TOKEN or q['token'] != seal(*app.model.export()):
        raise RuntimeError('Wrong binding')
    if abs(lab(app,'CHSH 45 Grad 1','lab')['value'] - 8**.5) > .00002:
        raise RuntimeError('Derived BB access')
    if lab(app,'Öffnen').get('value') != .1:
        raise RuntimeError('Lost correction')
    return {k:q[k] for k in ('token','replayed','controls')}


def resumed(folder,key):
    app=Studio(ROOT,folder)
    action(app,'load',key=key)
    again=certify(app)
    action(app,'learn',steps=32)
    final=certify(app)
    lab(app,'Widerruf')
    action(app,'detach')
    blocked(app)
    return dict(restart=again,final=final,detached=True)


def run():
    start=time.monotonic()
    with tempfile.TemporaryDirectory() as td:
        folder=Path(td)
        app=Studio(ROOT,folder)
        if app.current != BASE or lab(app,'Messnotiz Plus 10 % | 1 0 0')['field'] != 'achse':
            raise RuntimeError('Original')
        if (lab(app,'Angabe achse X')['value'],lab(app,'Korrektur ausgang Minus')['value']) != (.9,.1):
            raise RuntimeError('Intervention')
        lab(app,'Merken')
        action(app,'learn',steps=32)
        first=certify(app)
        action(app,'detach')
        blocked(app)
        proc=subprocess.run([sys.executable,'-X','utf8',__file__,'--resume',td,app.current],
                            text=True,capture_output=True,timeout=90,check=True)
        other=json.loads(proc.stdout)
        if other['restart']!=first or other['final']['replayed']!=64:
            raise RuntimeError('Process transfer')
        if lab(Studio(ROOT,folder),'Öffnen')['kind']!='unknown':
            raise RuntimeError('Reappearing note')
        # A single uninterrupted control must end in exactly the same state.
        control=Studio(ROOT,folder/'control')
        continuous=action(control,'learn',steps=64)['row']['token']
        if continuous != other['final']['token']:
            raise RuntimeError('Changed continuation')
        return dict(first=first,**other,verified_single_block=True,revoked=True,
                    continued_step=control.model.plan.t,original_parent=ROOT_TOKEN,
                    wall_s=round(time.monotonic()-start,3))


if __name__ == '__main__':
    if len(sys.argv)==4 and sys.argv[1]=='--resume':
        print(json.dumps(resumed(Path(sys.argv[2]),sys.argv[3])))
    else:
        print(json.dumps(run(),allow_nan=False))
