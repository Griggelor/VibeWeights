"""One anonymous first field per completion. Reuse the pinned N6 loaders."""
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT.parents[3]))
import inputs19 as prompts
sys.path.insert(0,str(ROOT.parent/'forage'))
import record


def first(s):
    m = re.match(r'^[ \t]*([A-Za-z]+|[0-9]+)(?=[\s.,!?;:]|$)',s)
    return m[1].lower() if m else ''


if __name__=='__main__':
    name = sys.argv[1]
    inputs = list(prompts.prompts())
    if name=='gemma':
        import free_gguf
        meta,outputs = free_gguf.collect(inputs)
    else:
        meta,outputs = record.generate(name,inputs)
    if len(outputs)!=len(inputs):
        raise ValueError('incomplete')
    data = dict(name=name,meta=meta,signature=prompts.signature(),answers=list(map(first,outputs)))
    raw = json.dumps(data,sort_keys=True,allow_nan=False,separators=(',',':'))+'\n'
    Path(name+'.json').write_bytes(raw.encode())
    for i in range(0,len(raw),1800):
        print('N19CAP',raw[i:i+1800].rstrip('\n'),flush=True)
    print('N19HASH',hashlib.sha256(raw.encode()).hexdigest(),flush=True)
