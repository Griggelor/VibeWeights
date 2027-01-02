"""One prospective replay using the exact frozen question planners."""
import json
from pathlib import Path
import sys
import blind
import blind_judge

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]))
import PT12N61_QUESTIONS as q
from PT12N61_QUESTIONS import s,z,g,ROOT


def tasks():
    hashes = json.loads((HERE/'captures.json').read_bytes())
    all_rows = []
    for k in s.HOSTS:
        raw = (HERE/(k+'.json')).read_bytes().replace(b'\r\n',b'\n')
        host = json.loads(raw)
        if (g.sha256(raw).hexdigest()!=hashes[k] or host['name']!=k
                or host['questions']!=blind.signature() or len(host['deltas'])!=192
                or host['meta']['sha256']!=s.old.s.read(k)['meta']['sha256']):
            raise ValueError('incompatible capture')
        all_rows.append(host['deltas'])
    a,b,c = blind.split()
    if [len(a),len(b),len(c)]!=[24,8,32] or len(set(a+b+c))!=64:
        raise ValueError('bad split')
    for i in range(8):
        yield a,b,[v[24*i:24*i+24] for v in all_rows],lambda x,i=i:blind_judge.truth(i,x),c


def control(tr,extra,lines,params,judge):
    obj = z.Growth(tr,extra,lines,params)
    asked = []
    for _ in range(24):
        token,x = obj.issue()
        obj.reply(token,judge(x))
        asked.append(x)
    return obj.contest().head,asked


def confirm():
    params = json.loads((ROOT/'selector.json').read_bytes())['new']['long']
    data = list(tasks())
    cells,plans = {},{}
    for tr,extra,lines,judge,exam in data:
        for mode in ('leader','pooled','support','equal','dispute','four','local',*s.HOSTS):
            seen = []
            def answer(x):
                if x not in tr+extra or x in seen or len(seen)>=24:
                    raise ValueError('unauthorized question')
                seen.append(x)
                return judge(x)
            if mode in ('four','local',*s.HOSTS):
                streams = [] if mode=='local' else lines if mode=='four' else [lines[s.HOSTS.index(mode)]]
                head,asked = control(tr,extra,streams,params,answer)
            else:
                head,trace,_ = q.run(tr,extra,lines,params,answer,mode)
                asked = [x for x,*_ in trace]
            if len(seen)!=24 or asked!=seen:
                raise ValueError('mismatched billing')
            tag = g.digest(head)
            cells[tag] = head
            plans.setdefault(mode,[]).append(dict(id=tag,queries=asked))
    if plans['four']!=plans['pooled']:
        raise ValueError('pooled differs from the original protocol')
    cold = s.old.s.evaluate_later(cells,exam)
    result = {}
    for mode,rows in plans.items():
        scores = [sum(a==data[i][3](x) for a,x in zip(cold[row['id']],exam,strict=True))
                  for i,row in enumerate(rows)]
        result[mode] = dict(right=sum(scores),tasks=scores,rows=rows)
        print(mode,sum(scores),scores,flush=True)
    bank = [[cells[r['id']] for r in pair] for pair in zip(plans['pooled'],plans['leader'],strict=True)]
    return dict(result=result,bank=bank)


if __name__=='__main__':
    s.old.save(HERE/'result.json',confirm())
