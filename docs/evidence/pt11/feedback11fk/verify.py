"""Check nine reports including one archived native run, without project imports."""
from hashlib import sha256
import json
from pathlib import Path

import combine
import verify_anchor
import verify_credit
import verify_clarify
import verify_native
import verify_outcome
import verify_sources
import verify_value

HERE = Path(__file__).resolve().parent
MODULES = {'outcome11fk':verify_outcome, 'adapt11fl':verify_sources, 'clarify11fm':verify_clarify,
           'value11fn':verify_value, 'local11fn2':verify_native, 'native11fn2':verify_native,
           'anchor11fo':verify_anchor, 'combine':combine, 'credit11fq':verify_credit}


def main():
    files = json.loads((HERE/'index.json').read_bytes())['files']
    if set(files)!={name+'.json' for name in MODULES}:
        raise ValueError('incomplete manifest')
    reports = {}
    for name in MODULES:
        path = HERE/(name+'.json')
        raw = path.read_bytes()
        if files[path.name]!=dict(bytes=len(raw),sha256=sha256(raw).hexdigest()):
            raise ValueError('changed file '+name)
        reports[name] = json.loads(raw)
    total = 0
    for name,module in MODULES.items():
        count = module.faults(reports[name])
        print(name, count, 'mutations rejected')
        total += count
    print(len(reports),'reports,',total,'mutations OK')


if __name__=='__main__':
    main()
