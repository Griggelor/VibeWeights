"""Balanced utility and accepted errors for CLINC150."""
import json
from pathlib import Path
import sys


def report(path):
    doc = json.loads(Path(path).read_bytes())
    for row in doc['rows']:
        print('n', row['n'], 'centered', row['centered'], 'repeats', row['repeats'],
              'outsiders', row['outside'], 'bytes', row['bytes'])
        for key in ('arms', 'clean'):
            n, m = 1200-(row['repeats'][-1] if key == 'clean' else 0), row['outside'][2]
            print(key, n, m, 'hit wrong lost outside-rejected outside-accepted empty worst-topic cross-topic %')
            for name, result in row[key].items():
                if (sum(result['topics']) != result['correct']
                        or result['unknown_accepted'] + result['rejected'] != m
                        or result['correct'] + result['lost'] != row[key]['accept']['correct']
                        or result['correct'] + result['wrong'] > n):
                    raise ValueError('inconsistent classes')
                utility = 50*(result['correct']/n+result['rejected']/m)
                print(name, *(result[k] for k in ('correct', 'wrong', 'lost', 'rejected',
                                                  'unknown_accepted', 'empty')),
                      min(result['topics']), result['cross_topic'], round(utility, 4))


if __name__ == '__main__':
    report(sys.argv[1] if len(sys.argv)>1 else Path(__file__).with_name('jq.json'))
