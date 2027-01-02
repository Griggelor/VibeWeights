"""Replay a recorded, budgeted lesson. No unrecorded teacher responses."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from vibeweights import choice12 as c, growth12 as g


class Next(Exception):
    pass


def run(mode,i,replies):
    raw = json.loads((ROOT/'Messungen.json').read_bytes())
    if raw['checksum']!=g.digest(raw['data']):
        raise ValueError('invalid lesson')
    packet = raw['data'][i]
    tr,extra = packet['tr'],packet['extra']
    replies = iter(replies)
    names = ('Qwen3','Phi','Granite','Gemma')
    offers = {str(n):row for n,row in enumerate(packet['signals'])}
    if mode=='demo':
        if i<8:
            from fresh_judge import truth
        else:
            from confirm_judge import truth
    def ask(x):
        if mode=='demo':
            return truth(i%8,x)
        try:
            return int(next(replies))
        except StopIteration:
            raise Next(x) from None
    pupil = c.Student(tr,extra)
    try:
        pupil.visit('self',None,ask,budget=4)
        after,path = c.shop(pupil,offers,lambda k,x:offers[k][tr.index(x)],ask,refinements=3)
    except Next as prompt:
        return dict(question=str(prompt))
    events = {'adopt':'Wirtsvorschlag gewählt','revise':'eigene Alternative gewählt',
              'keep':'bisherigen Kopf behalten'}
    messages = [f"{names[int(r['source'])]} | {r['reads']} Messwerte | {events[r['outcome']]}" for r in path]
    return dict(head=after.head,messages=messages)


if __name__=='__main__':
    print(json.dumps(run(sys.argv[1],int(sys.argv[2]),sys.argv[3])))
