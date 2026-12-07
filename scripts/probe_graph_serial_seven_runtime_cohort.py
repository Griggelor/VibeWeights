"""Fresh continuation cohort, generated without inference from all prior exclusions."""
import argparse,json,random,zipfile
from pathlib import Path
from collections import Counter
from vibeweights.factory import digest
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.social_serial import require
from probe_graph_serial_seven_assimilation_cohort import audit,expected,sample,PAIRS
from vibeweights.reachability_protocol import decode,structural_signature
from probe_graph_serial_independent_topology import cyclic
PRIOR='f401302233041a07b66c81b58f022866f6b2ac68db0818dc516fede62ad0252c'

def check(data,excluded,*,prior_count=9341):
    require(len(excluded)==len(set(excluded))==prior_count and set(data)=={'practice','held'},'runtime prior exclusions')
    seen=set(excluded);payloads=set()
    for phase in ('practice','held'):
        groups={};counts=Counter();dist=Counter()
        for r in data[phase]:
            p=r['payload'];require(_hash(p) not in payloads and r['expected']==expected(p),'runtime independent labels')
            payloads.add(_hash(p));counts[r['family']]+=1
            if r['family']=='opaque':
                require(r['structure'] is None and r['expected'] is None and p[0] in (77,98,99),'runtime opaque')
                continue
            n,e,s,t=decode(p[1:]);sig=structural_signature(n,e)
            require(sig==r['structure'] and sig not in seen and r['family']==str(p[0]) and r['topology'] in ('dag','cyclic') and cyclic(n,e)==(r['topology']=='cyclic'),'runtime fresh structure')
            groups.setdefault(sig,[]).append(r)
        for sig,g in groups.items():
            if len(g)==2:
                x,y=g;require(x['family']==y['family']=='26' and x['pair_id']==y['pair_id']==_hash(sorted(_hash(r['payload']) for r in g)) and {r['expected'] for r in g}=={-1.,1.} and decode(x['payload'][1:])[:3]==decode(y['payload'][1:])[:3],'runtime matched pair')
                dist[tuple(sorted(r['distance'] for r in g))]+=1
            else:
                require(len(g)==1 and g[0]['pair_id'] is None,'runtime single')
                if g[0]['family']=='26':require(g[0]['distance'] is None,'runtime unreachable');dist[None]+=1
            seen.add(sig)
        want=Counter({str(t):2 if phase=='practice' else 4 for t in (21,22,23,24)})+Counter({'26':8 if phase=='practice' else 14,'opaque':2 if phase=='practice' else 4})
        require(counts==want and dist==Counter(PAIRS[:4] if phase=='practice' else PAIRS)+(Counter({None:2}) if phase=='held' else Counter()),'runtime exact quotas')
    require(len(payloads)==52 and len(seen)==prior_count+36,'runtime complete exclusion update')

def generate(source):
    require(digest(source)==PRIOR,'runtime original cohort archive')
    with zipfile.ZipFile(source) as z:
        old={p:json.loads(z.read('cohort/'+p+'.json')) for p in ('practice','held')};excluded=json.loads(z.read('cohort/excluded.json'))
    audit(old,excluded);excluded=sorted(set(excluded)|{r['structure'] for rows in old.values() for r in rows if r['structure'] is not None});seen=set(excluded);data={}
    for phase in ('practice','held'):
        rng=random.Random(241101+(phase=='held'));rows=[]
        for tag in (21,22,23,24):
            for y in (-1.,1.):
                for family in (('dag',) if phase=='practice' else ('dag','cyclic')):rows+=sample(rng,seen,tag,family,want=y)
        for i,pair in enumerate(PAIRS[:4] if phase=='practice' else PAIRS):rows+=sample(rng,seen,26,'cyclic' if i%2 or pair==(10,11) else 'dag',pair=pair)
        if phase=='held':
            for family in ('dag','cyclic'):rows+=sample(rng,seen,26,family,unreachable=True)
        for i,tag in enumerate((77,98) if phase=='practice' else (77,98,99,99)):
            rows.append({'payload':[tag,241000+(phase=='held')*100+i],'expected':None,'family':'opaque','topology':None,'structure':None,'pair_id':None,'distance':None})
        rng.shuffle(rows);data[phase]=rows
    check(data,excluded);return data,excluded

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();data,excluded=generate(a.source);a.output.mkdir(exist_ok=False);_write(a.output/'data.json',data);_write(a.output/'excluded.json',excluded);_write(a.output/'pins.json',{'data_sha256':_hash(data),'excluded_sha256':_hash(excluded),'prior_exclusions':9341,'new_structures':36,'practice':18,'held':34,'native_calls':0});print((a.output/'pins.json').read_text())
