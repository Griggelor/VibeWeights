"""Interleaved training, three scoped revocations and isolated process probes."""
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile

from challenge11bm import parameters
from vibeweights.durable11bm import Durable
from vibeweights.scoped11bn import Scoped

OUT = Path(__file__).resolve().parents[1] / 'tmp' / 'bn'
FIELDS = {'fahrt': {'halt', 'tempo'}, 'versand': {'porto', 'warenwert'},
          'messnotiz': {'achse', 'ausgang'}}
FACTS = {'halt': '0 s', 'tempo': '2 m/s', 'porto': '0 €', 'warenwert': '0 €',
         'achse': 'X', 'ausgang': 'Plus'}


def prompts(i):
    return {'fahrt': f'Fahrt Zeit {i} s', 'versand': f'Versand Freigrenze {i} €',
            'messnotiz': f'Messnotiz {i} % | 0.1 0.2 0.3'}


def train(agent):
    replies = 0
    for step in range(24):
        x = 1 + 2*(step % 10)
        for family, prompt in prompts(x).items():
            result = agent.execute(prompt)
            remaining = FIELDS[family].copy()
            if result['selection'] != 'adaptive':
                raise AssertionError('training route')
            while result['kind'] == 'missing':
                key = result['field']
                remaining.remove(key)
                replies += 1
                result = agent.execute(f'Angabe {key} {FACTS[key]}')
            gold = .5 + .05*(1-2*x/100) if family == 'messnotiz' else 0
            if result['kind'] != 'result' or abs(result['value']-gold) > 1e-10:
                raise AssertionError('training answer')
    if agent.updates != 72:
        raise AssertionError('training count')
    return replies


def probe(agent, seed):
    fields = {}
    for family, legal in FIELDS.items():
        # Match the random stream separately in each family, including after
        # the last tombstone. No feedback or RNG state is persisted by probing.
        agent.rng = random.Random(9200 + seed)
        fields[family] = []
        for i in range(2, 21, 2):
            row = agent.execute(prompts(i)[family])
            if row['selection'] != 'adaptive' or row['field'] not in legal:
                raise AssertionError('probe route')
            fields[family].append(row['field'])
    return fields


def trial(folder, seed, args):
    path = folder / 'profile.sqlite3'
    agent = Scoped(*args, path=path, seed=7100+seed)
    replies = train(agent)
    empty = probe(Durable(*args, path=folder/'empty.sqlite3'), seed)
    previous = probe(Scoped(*args, path=path), seed)
    steps = []
    removed = set()
    for family in FIELDS:
        removed.add(family)
        result = agent.execute('Widerruf ' + family.capitalize())
        before = path.read_bytes()
        worker = subprocess.run([sys.executable, '-B', __file__, '--probe', str(path), str(seed)],
                                capture_output=True, text=True, timeout=45, check=True)
        measured = json.loads(worker.stdout)
        if path.read_bytes() != before or result['updates'] != 24*(3-len(removed)):
            raise AssertionError('measurement leakage or update count')
        for key in FIELDS:
            expected = empty if key in removed else previous
            if measured[key] != expected[key]:
                raise AssertionError('wrong decisions after restart')
        changes = sum(a != b for a,b in zip(previous[family], measured[family], strict=True))
        steps.append(dict(scope=family, changed=changes, cold_matches=10*len(removed),
                          preserved=10*(3-len(removed)), updates=result['updates']))
        previous = measured
        agent = Scoped(*args, path=path)
    return dict(seed=7100+seed, replies=replies, steps=steps)


def run():
    work = OUT / 'scoped'
    work.mkdir(parents=True, exist_ok=True)
    args = parameters()
    rows = []
    for seed in range(4):
        with tempfile.TemporaryDirectory(dir=work) as folder:
            rows.append(trial(Path(folder), seed, args))
    steps = [s for row in rows for s in row['steps']]
    totals = {k: sum(s[k] for s in steps) for k in ('changed', 'cold_matches', 'preserved')}
    if not totals['changed']:
        raise AssertionError('insensitive probe')
    data = dict(trials=rows, totals=totals, process_restarts=len(steps))
    (OUT / 'scoped.json').write_text(json.dumps(data, indent=2)+'\n', encoding='utf8')
    print(json.dumps(data))


if __name__ == '__main__':
    if sys.argv[1:2] == ['--probe']:
        print(json.dumps(probe(Scoped(*parameters(), path=sys.argv[2]), int(sys.argv[3]))))
    else:
        run()
