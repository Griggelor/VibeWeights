"""Rebuild both linear readouts from binary uses, then all post-withdrawal choices."""
from pathlib import Path
import runpy

HERE = Path(__file__).parent
gp = runpy.run_path(str(HERE/'verify_gp.py'))
gg = runpy.run_path(str(HERE.parent/'social11gf/verify_gg2.py'))
gh = gp['gh']
norm,rnd,trust = gh['norm'],gh['nearest'],gh['trust']
wire,digest = gp['wire'],gp['digest']
WORDS,WORLDS = gp['WORDS'],gp['WORLDS']
ARMS = ('target','selected','gh','uniform','same_gh','rotated','learned')
U = 1000000


def dot(x,y):
    return sum(a*b for a,b in zip(x,y,strict=True))


def matrices(own,counts,rows):
    result = {}
    for w in WORDS:
        vs = [r for (s,k),r in rows.items() if k==w]
        if not vs:
            continue
        def cos(x,y):
            return (-1 if dot(x,y)<0 else 1)*max(trust(x,y),trust([-z for z in x],y))
        a = cos(*vs) if len(vs)==2 else 0
        v = own[w]
        c = counts[w]
        f = rnd(c*U,c+4)
        rel = [cos(x,v) for x in vs]
        matrix = [[z*U,z*f,z*rnd(sum(rel),len(vs))]+[0]*7 for z in norm(v)]
        for x,r in zip(vs,rel,strict=True):
            terms = (U,f,U*(not c),r,abs(r),a,rnd(r*a,U))
            for line,h in zip(matrix,norm(x),strict=True):
                for i,t in enumerate(terms,3):
                    line[i] += h*t
        result[w] = [[rnd(t,10**9*(1 if i<3 else len(vs))) for i,t in enumerate(line)] for line in matrix]
    return result


def shared(data,packets):
    uniform,actions,_,_,_,_,later = gp['simulate'](data,packets,'uniform',10)
    path = bytes.fromhex(actions)
    count = {w:n+path.count(WORDS.index(w)) for w,n in data[2].items()}
    own = {w:[a-b for a,b in zip(later[w],data[5][w])] for w in WORDS}
    return uniform,[(own,count),(later,{w:c+4 for w,c in count.items()})]


def calibration():
    sessions = []
    for seed in range(24000,24128):
        data = gp['materials'](seed)
        for world in WORLDS:
            packets,_ = gp['market'](seed,world,data)
            _,stages = shared(data,packets)
            for i,(own,count) in enumerate(stages):
                matrices_ = matrices(own,count,packets)
                for w,x in data[-1][i:24:2]:
                    design = [dot(x,col) for col in zip(*matrices_[w])] if w in matrices_ else [0]*10
                    sessions.append((design,1-2*gp['label'](data[1][w],x)))
    control = [(x,y) for (x,_),(_,y) in zip(sessions,sessions[1:]+sessions[:1],strict=True)]
    return (len(sessions),digest(wire(sessions)),gg['solve'](sessions,1000,12),gg['solve'](control,1000,12))


def head(own,count,packets,weights):
    rows = matrices(own,count,packets)
    return {w:[dot(v,weights) for v in rows[w]] if w in rows else own[w] for w in WORDS}


def reconstruct():
    uses,training,weights,rotated = calibration()
    rows,plans,removed = [],[],[]
    for seed in range(24128,24384):
        data = gp['materials'](seed)
        tasks = data[-1]
        for world in WORLDS:
            packets,_ = gp['market'](seed,world,data)
            uniform,stages = shared(data,packets)
            base = [gp['simulate'](data,packets,arm,10) for arm in ARMS[:3]]
            heads = [h for b in base for h in b[0]]+list(uniform)
            heads.extend(gp['views']('gh',v,{k:(r,[]) for k,r in packets.items()}) for v,_ in stages)
            heads.extend(head(*pair,packets,t) for t in (rotated,weights) for pair in stages)
            answers = [gp['predict'](h,tasks) for h in heads]
            cuts = [gp['predict'](head(*stages[-1],{k:r for k,r in packets.items() if k!=key},weights),tasks)
                    for key in sorted(packets)]
            plans.append(answers)
            removed.append(cuts)
            costs = [0,10-len(packets),len(packets),0]
            rows.append([seed,world,costs,10-bytes.fromhex(base[1][1]).count(20),gp['masks'](data,answers)])
    stats = {}
    for world in WORLDS:
        stats[world] = []
        for j in range(2):
            trials = [r[-1][j::2] for r in rows if r[1]==world]
            results = [[int(v[6:],16).bit_count() for v in column] for column in zip(*trials)]
            single = [sum(int(v[:6],16).bit_count() for v in column) for column in zip(*trials)]
            diffs = {a:gh['diff']([x-y for x,y in zip(results[-1],column)])
                     for a,column in zip(ARMS[:-1],results[:-1],strict=True)}
            stats[world].append(dict(triple=list(map(sum,results)),single=single,diffs=diffs,
                                     passed=all(d>0 and w>l for d,w,l,*_ in diffs.values())))
    return dict(schema='vw-fusion-1',published=0,arms=ARMS,training=training,uses=uses,
                weights=weights,rotated=rotated,rows=rows,summary=stats,replay=digest(wire(plans)),
                isolated=digest(wire([p[-2:] for p in plans])),removed=digest(wire(removed)),
                passed=stats['independent'][1]['passed'] and stats['shared'][1]['passed'])


if __name__=='__main__':
    expected = reconstruct()
    if wire(expected)+b'\n'!=(HERE/'fusion11gp2.json').read_bytes():
        raise ValueError('inconsistent GP2 evidence')
    print('GP2: 12288 paid calibration decisions, 1024 trials and 6912 removals verified')
