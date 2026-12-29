"""Recompute the transfer experiment with the earlier independent GP and GP2 graders."""
import json
from pathlib import Path
from random import Random
import runpy

HERE = Path(__file__).parent
m = runpy.run_path(str(HERE/'verify_gp2.py'))
gp,gh,wire = (m[k] for k in ('gp','gh','wire'))
PIN = 'cc4ef8ed39f85f700d0e4477b5f1f17333c94a786b885b506392b38357e56b22'


def reconstruct():
    raw = (HERE/'fusion11gp2.json').read_bytes()
    if m['digest'](raw)!=PIN:
        raise ValueError('invalid calibration')
    weights = json.loads(raw)['weights']
    rows,replay = [],[]
    for seed in range(24384,24512):
        data = gp['materials'](seed)
        for world in ('partial','unrelated','one_bad'):
            packets = {}
            for i,source in enumerate('AB'):
                rules = {}
                for w,v in data[1].items():
                    r = Random(f'gp2-{world}-{seed}-{i}-{w}')
                    if world=='partial':
                        rules[w] = [z*(1-2*(r.randrange(5)==0)) for z in v]
                    elif world=='one_bad':
                        rules[w] = [z*(1-2*((seed+i)%2==0)) for z in v]
                    else:
                        rules[w] = gh['x'](r.randrange(512))
                for w,x in gp['signed'](seed,rules,data[0],i).items():
                    packets[source,w] = x
            uniform,stages = m['shared'](data,packets)
            heads = list(gp['simulate'](data,packets,'target',10)[0])+list(uniform)
            imports = {key:(p,[]) for key,p in packets.items()}
            heads.extend(gp['views']('gh',v,imports) for v,_ in stages)
            heads.extend(m['head'](v,n,packets,weights) for v,n in stages)
            answers = [gp['predict'](h,data[-1]) for h in heads]
            replay.append(answers)
            rows.append([seed,world,gp['masks'](data,answers)])
    return dict(schema='vw-fusion-transfer-1',published=0,source=PIN,
                arms=['target','uniform','same_gh','learned'],rows=rows,
                replay=m['digest'](wire(replay)))


if __name__=='__main__':
    if wire(reconstruct())+b'\n'!=(HERE/'stress11gp2.json').read_bytes():
        raise ValueError('transfer experiment mismatch')
    print('GP2: 384 additional trials with frozen weights verified')
