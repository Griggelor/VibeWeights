"""Run PT11AK on the separately supplied EPFL archive."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from episodes11ah import capture
from vibeweights.questions11ak import run, competing_views

if __name__ == '__main__':
    rows, pairs, labels = capture(sys.argv[1])
    result = run(rows, pairs, labels)
    print("PT11AK VIEW " + json.dumps(competing_views(rows, pairs), sort_keys=True))
    # A key makes each compact record independently identifiable.
    records = [{'key': 'setup', **{k: v for k, v in result.items() if k not in ('before', 'withdrawal')}},
               {'key': 'withdrawal', **{k: v for k, v in result['withdrawal'].items() if k != 'after'}}]
    for phase, data in [('before', result['before']), ('after', result['withdrawal']['after'])]:
        for coverage, value in data['coverages'].items():
            records.append({'key': f'{phase}_{coverage}', 'examined': data['examined'],
                            'uncertain': data['uncertain'], 'initial_features': data['initial_features'], **value})
    for record in records:
        line = 'PT11AK ASK ' + json.dumps(record, sort_keys=True, separators=(',', ':'), allow_nan=False)
        if len(line.encode('utf-8')) >= 8000:
            raise ValueError('PT11AK output exceeds 8 KB')
        print(line)
