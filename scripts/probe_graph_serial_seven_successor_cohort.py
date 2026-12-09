"""Pre-register two fresh successor segments without inference."""
import argparse,json,random
from pathlib import Path
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.social_serial import require
from probe_graph_serial_seven_runtime_cohort import check,sample,PAIRS
from vibeweights.serial_shortest_skill import independent_distance
ROOT_DATA='881be51d6846063d08fc9190373b8e85bcbe30aa759ff244aeba2c577e01b0f6'
ROOT_EXCLUDED='a76c0b13b16466678fe7ab57feda2d7390d64a0204bc3a4106030e05c21650bc'

def structures(data):return {r['structure'] for rows in data.values() for r in rows if r['structure'] is not None}
def load(p):return json.loads(Path(p).read_text())
def generate(root):
    old=load(root/'data.json');excluded=load(root/'excluded.json')
    require(_hash(old)==ROOT_DATA and _hash(excluded)==ROOT_EXCLUDED,'successor exact original cohort');check(old,excluded)
    seen=set(excluded)|structures(old);result=[]
    for ordinal in (2,3):
        before=sorted(seen);data={}
        for phase in ('practice','held'):
            rng=random.Random(242101+1000*ordinal+(phase=='held'));rows=[]
            for tag in (21,22,23,24):
                for y in (-1.,1.):
                    for family in (('dag',) if phase=='practice' else ('dag','cyclic')):rows+=sample(rng,seen,tag,family,want=y)
            for i,pair in enumerate(PAIRS[:4] if phase=='practice' else PAIRS):rows+=sample(rng,seen,26,'cyclic' if i%2 or pair==(10,11) else 'dag',pair=pair)
            if phase=='held':
                for family in ('dag','cyclic'):rows+=sample(rng,seen,26,family,unreachable=True)
            for i,tag in enumerate((77,98) if phase=='practice' else (77,98,99,99)):
                rows.append({'payload':[tag,242000+1000*ordinal+100*(phase=='held')+i],'expected':None,'family':'opaque','topology':None,'structure':None,'pair_id':None,'distance':None})
            rng.shuffle(rows);data[phase]=rows
        check(data,before,prior_count=9377+36*(ordinal-2))
        require(all(r['distance']==independent_distance(r['payload']) for rr in data.values() for r in rr if r['family']=='26'),'successor independent distances')
        result.append({'ordinal':ordinal,'data':data,'excluded':before})
    require(len(seen)==9449,'successor exact cumulative exclusions')
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();rows=generate(a.root);_write(a.output,rows);print(_hash(rows))
