"""Cross the provenance of the questions with that of the growing weights."""
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent/'evidence'/'pt12'/'paths'))
from grow import follow,s,z,g,ROOT


def cross(name):
    data = list(follow() if name=='later' else s.tasks(name))
    params = json.loads((ROOT/'selector.json').read_bytes())['new']['long']
    reference = json.loads((ROOT.parents[2]/'PT12N60_AUDIT.json').read_bytes())[name]['24']
    saved = json.loads((ROOT/('growth-'+name+'.json')).read_bytes())
    cells,groups = {},{}
    for i,(tr,extra,lines,judge,exam) in enumerate(data):
        modes = {k:[v] for k,v in zip(s.HOSTS,lines,strict=True)}
        modes.update(local=[],four=lines)
        for asker,signals in modes.items():
            obj = z.Growth(tr,extra,signals,params)
            for _ in range(24):
                key,x = obj.issue()
                obj.reply(key,judge(x))
            if asker=='four' and [x for _,x,_,_ in obj.history]!=saved['queries'][i][:24]:
                raise ValueError('probe drift')
            for owner,streams in modes.items():
                if asker!=owner and 'four' not in (asker,owner):
                    continue
                learner = z.Growth(tr,extra,streams,params)
                for _,x,y,_ in obj.history:
                    learner._events.append((learner.keys.index(x),y,1))
                head = learner.contest().head
                tag = g.digest(head)
                cells[tag] = head
                groups.setdefault(asker+'->'+owner,[]).append(tag)
    cold = s.old.s.evaluate_later(cells,exam)
    result = {}
    for pair,tags in groups.items():
        a,b = pair.split('->')
        scores = [sum(answer==data[i][3](x) for answer,x in zip(cold[tag],exam,strict=True))
                  for i,tag in enumerate(tags)]
        if a==b and scores!=reference[a]:
            raise ValueError('unmatched diagonal')
        result[pair] = scores
    print(name,{k:sum(v) for k,v in result.items()},flush=True)
    return result


if __name__=='__main__':
    s.old.save(ROOT.parents[2]/'PT12N60_CROSS.json',{n:cross(n) for n in ('new','later')})
