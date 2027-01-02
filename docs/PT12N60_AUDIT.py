"""Post-hoc equal-budget comparisons and task-level attribution for N60."""
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent/'evidence'/'pt12'/'paths'))
from grow import follow,s,z,g,ROOT,Reset

def audit(name):
    data = list(follow() if name=='later' else s.tasks(name))
    params = json.loads((ROOT/'selector.json').read_bytes())['new']['long']
    original = json.loads((ROOT/('growth-'+name+'.json')).read_bytes())
    cells,rows = {},[]
    for i,(tr,extra,lines,judge,exam) in enumerate(data):
        modes = {k:[v] for k,v in zip(s.HOSTS,lines,strict=True)}
        modes.update(local=[],four=lines,shift=[v[5:]+v[:5] for v in lines],
                     reverse=list(reversed(lines)))
        row = {}
        for mode,streams in modes.items():
            obj = z.Growth(tr,extra,streams,params)
            other = Reset(tr,extra,streams,params) if mode=='four' else None
            for t in range(1,33):
                key,x = obj.issue()
                y = judge(x)
                obj.reply(key,y)
                if other is not None:
                    other._events.append((obj.keys.index(x),y,1))
                    other._cache = None
                if t not in (8,16,24,32):
                    continue
                state = obj.contest()
                heads = {mode:state.head}
                if other is not None:
                    heads.update(fixed=state.heads[0],reset=other.contest().head,
                                 no_credit=state.heads[min(range(4),key=state.errors.__getitem__)])
                for k,head in heads.items():
                    tag = g.digest(head)
                    cells[tag] = head
                    row.setdefault(str(t),{})[k] = tag
                    ref = dict(local='local_growth',four='growth',reverse='growth').get(k,k)
                    saved = original['events'][i][str(t)]['ids']
                    if ref in saved and saved[ref]!=tag:
                        raise ValueError('incompatible trajectory')
            if mode in ('four','reverse') and [x for _,x,_,_ in obj.history]!=original['queries'][i]:
                raise ValueError('source order changed probes')
        rows.append(row)
    cold = s.old.s.evaluate_later(cells,exam)
    result = {}
    for t in rows[0]:
        table = {}
        for k in rows[0][t]:
            table[k] = [sum(a==data[i][3](x) for a,x in zip(cold[row[t][k]],exam,strict=True))
                        for i,row in enumerate(rows)]
        result[t] = table
        print(name,t,{k:sum(v) for k,v in table.items()})
        if t=='24':
            for k,v in table.items():
                print(k,v,'difference',[a-b for a,b in zip(table['four'],v)])
    return result


if __name__=='__main__':
    s.old.save(ROOT.parents[2]/'PT12N60_AUDIT.json',{n:audit(n) for n in ('new','later')})
