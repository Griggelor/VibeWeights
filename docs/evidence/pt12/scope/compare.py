"""Exploratory ablations on two opened streams, prospective replication on five new ones."""
import json
from pathlib import Path
import sys
import study as t


NEW = (2813,2843,2861,2903,3011)
METHODS = ['parent','active','active+cautious','reference+cautious','spread+cautious',
           'fixed+cautious','active/noise','active+cautious/noise','active+cautious/missing',
           'active+cautious/flip']


def run(seed):
    methods = METHODS if seed in NEW else METHODS+['active+guard','active+gap']
    result = t.measure(seed,methods)
    if seed not in NEW:
        original = json.loads((t.ROOT/f'result-{seed}.json').read_bytes())
        if result['active']!=original['active']:
            raise ValueError('original replay drift')
    # Preserve paired counts, not a second copy of every operator.
    return {name:dict(total=data['total'],rows=[
        [row[k] for k in ('kind','live','end','harm','end_harm','exact')] for row in data['rows']])
        for name,data in result.items()}


if __name__=='__main__':
    seeds = (2711,2789) if sys.argv[1]=='pilot' else NEW
    raw = t.e.encode({str(seed):run(seed) for seed in seeds})+b'\n'
    path = t.ROOT/('comparison-'+sys.argv[1]+'.json')
    if sys.argv[2:]==['--record']:
        path.write_bytes(raw)
    elif path.read_bytes()!=raw:
        raise ValueError('replication differs')
