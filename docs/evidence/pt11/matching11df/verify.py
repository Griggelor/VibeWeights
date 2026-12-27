"""Offline consistency of the recorded evidence. Does not authenticate the CI service."""
from hashlib import sha256
import json
from pathlib import Path
import re


NAMES = 'matching roles curriculum questions invariant event fourth preference context sensitivity cancel'.split()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify(root):
    index = json.loads((root/'index.json').read_bytes())
    require(set(index) == {k+'.json' for k in NAMES}, 'incomplete index')
    results = {}
    for key in NAMES:
        name = key+'.json'
        meta = index[name]
        data = (root/name).read_bytes()
        require(sha256(data).hexdigest() == meta['replay'], 'digest mismatch in '+name)
        source = f"https://github.com/Griggelor/VibeWeights/actions/runs/{meta['run']}/job/{meta['job']}"
        require(re.fullmatch('[a-f0-9]{40}', meta['commit']) and meta['source'] == source, name)
        results[key] = json.loads(data)
    df, dg, curriculum, dh, invariant, event, di, dj, dk, dl, last = (results[k] for k in NAMES)
    require(all(report['de'] == df['de'] for report in
                (dg, curriculum, dh, invariant, event, dj, dl, last)), 'DE parent')
    require(df['arms']['native']['live']['digest'] == dh['origin']['digest'], 'DF baseline')
    require(dg['sha256'] == curriculum['pins']['base'], 'DG parent')
    require(event['reader'] == curriculum['pins']['chosen'] == dj['reader'] == dk['receiver'], 'DG2')
    require(invariant['evidence'] == event['evidence'] and len(event['forms']) == 8, 'DH2 source')
    require(all(v == invariant['results']['native'] for v in event['forms']), 'event decisions')
    require(event['withdrawn']['digest'] == invariant['results']['empty']['digest'], 'withdrawal')
    require(event['published'] == 0 and event['restored'] == len(event['single']) == 16, 'host')
    require(di['record']['depth'] == 4 and len(di['record']['mlps']) == 4, 'four blocks')
    for row in [di['relations']['ngrams'], *di['relations']['features'].values()]:
        require(row['correct']+row['wrong']+row['abstain'] == 192 and
                row['correct'] == sum(row['by_split'].values()), 'CZ control')
    require(dk['word'] == dj['pin'] and dk['old']['groups']['all']['word'] == dj['readings']['raw'],
            'DJ decisions')
    require(dj['reference'] == dl['raw'] == last['raw'] and dj['stable'] == dl['previous']
            and dl['current'] == last['previous'], 'sensitivity baselines')
    require(all(r['bytes'] < 1 << 20 for r in (dj, dl, last)), 'size')
    require(dj['single_flips'] == dl['tested'] == last['tested'] == 128*1024 and
            dj['stable_violations'] == dl['violations'] == last['violations'] == 0, 'single errors')
    for report, current in [(dl, 'current'), (last, 'both')]:
        require(report['lost'] == 0 and all(report['previous'][k]+report['additional'][k]
                == report[current][k] for k in ('correct', 'wrong')), 'stable directions')
    return len(results)


if __name__ == '__main__':
    print(verify(Path(__file__).parent), 'reports verified')
