"""Studio continuity pilot. Uses an isolated profile and a real 8192-step fixture."""
from collections import Counter
import json
from pathlib import Path
import tempfile
import time
from unittest.mock import patch

from studio11ay import ROOT, Studio, seal
from study11bc import parent


def chat(app, text):
    return app.handle(dict(op='chat', reader='questions', text=text))


def learn(app):
    return app.handle(dict(op='learn', current=app.current, steps=32))


def run():
    start = time.process_time()
    checkpoint = parent()[2]
    with tempfile.TemporaryDirectory() as td:
        folder = Path(td)
        control = Studio(ROOT, folder/'control')
        initial = control.row['token']
        expected = [learn(control)['row']['token'], learn(control)['row']['token']]
        if initial == expected[0] or expected[0] == expected[1]:
            raise RuntimeError('No real change')

        local = folder/'line'
        app = Studio(ROOT, local)
        question = chat(app, 'Messnotiz Plus 10 % | 1 0 0')
        answered = chat(app, 'Angabe achse X')
        corrected = chat(app, 'Korrektur ausgang Minus')
        chat(app, 'Merken')
        app = Studio(ROOT, local)
        restored = chat(app, 'Öffnen')
        if (question.get('field'), answered.get('value'), corrected.get('value'),
                restored.get('value')) != ('achse', .9, .1, .1):
            raise RuntimeError('Missing correction')
        before = {p.name: p.read_bytes() for p in local.iterdir()}
        for operation in ('studio11ay.save_json', 'studio11ay.shutil.copyfileobj'):
            with patch(operation, side_effect=OSError('simulated interruption')):
                try:
                    learn(app)
                except OSError as err:
                    if str(err) != 'simulated interruption':
                        raise
                else:
                    raise RuntimeError('Fault not reached')
            if (seal(*app.model.export()) != initial or app.row['token'] != initial or
                    before != {p.name: p.read_bytes() for p in local.iterdir()}):
                raise RuntimeError('Partial state')

        stats = Counter({k: v[0] for k, v in app.model.plan.stats.items()})
        corrections = sum(app.model.costs.values())
        expressions = len(app.model.log)
        actual = []
        active = []
        for i in range(2):
            new = learn(app)
            key = app.current
            actual.append(new['row']['token'])
            app = Studio(ROOT, local)
            app.handle(dict(op='load', key=key))
            if seal(*app.model.export()) != expected[i]:
                raise RuntimeError('Replay drift')
            try:
                chat(app, 'Öffnen')
            except ValueError as exc:
                if 'BB-Messlabor' not in str(exc):
                    raise
                active.append(False)
            else:
                active.append(True)
        if expected != actual or any(active):
            raise RuntimeError('Incorrect parent binding')
        visits = Counter({k: v[0] for k, v in app.model.plan.stats.items()}) - stats
        if sum(visits.values()) != 64:
            raise RuntimeError('Lost steps')
        outcome = dict(confirmed=answered['value'], corrected=restored['value'], visits=dict(visits),
                       extra_drills=sum(app.model.costs.values())-corrections,
                       added_expressions=len(app.model.log)-expressions, steps=app.model.plan.t,
                       stored_bytes=sum(p.stat().st_size for p in local.glob('s-*')),
                       interrupted=2, partial_files=0, matched=2, questions_after_learning=active)
        app.load('16521-free-8192')
        chat(app, 'Widerruf')
        rebooted = Studio(ROOT, local)
        if chat(rebooted, 'Öffnen')['kind'] != 'unknown' or rebooted.row['token'] != initial:
            raise RuntimeError('Reappearing note')
        if parent()[2] != checkpoint:
            raise RuntimeError('BB modified')
        elapsed = time.process_time()-start
        if elapsed > 90:
            raise RuntimeError('Budget')
        return dict(**outcome, revoked_at_original=True, checkpoint=checkpoint, parent=initial,
                    cpu_s=round(elapsed, 4), continuous=False, release=False)


if __name__ == '__main__':
    print(json.dumps(run(), allow_nan=False, ensure_ascii=False))
