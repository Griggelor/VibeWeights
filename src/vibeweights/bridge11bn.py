"""Offline local teaching on a sparse decision graph. Python standard library only."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path
import sys


def canonical(obj):
    return json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode()


def unique(entries):
    data=dict(entries)
    if len(entries)!=len(data):
        raise ValueError('duplicate key')
    return data


def distance(value,limit):
    return type(value) in (float,int) and math.isfinite(value) and 0<=value<=limit


def validate(graph):
    if type(graph) is not dict or set(graph)!={'anchors','nodes','bytes'}:
        raise ValueError('invalid graph')
    a,g=graph['anchors'],graph['nodes']
    if (type(a) is not list or len(a)<2 or type(g) is not dict or not g
            or not all(type(k) is str and k.startswith('de') and k[2:].isalpha() for k in a)
            or sorted(set(a))!=a or type(graph['bytes']) is not int or graph['bytes']<1):
        raise ValueError('invalid anchors')
    keys=set(a)
    for k,node in g.items():
        if (type(k) is not str or k[:2] not in ('en','it','fr') or not k[2:].isalpha()
                or type(node) is not dict or set(node)!={'raw','mutual','learned','margin','peers'}
                or node['raw'] not in keys or type(node['mutual']) is not bool
                or (node['learned'] is not None and node['learned'] not in keys)
                or not distance(node['margin'],1) or type(node['peers']) is not dict
                or set(node['peers'])!={'en','it','fr'}-{k[:2]}):
            raise ValueError('invalid prediction')
        for lang,edge in node['peers'].items():
            if (type(edge) is not list or len(edge)!=2 or type(edge[0]) is not str
                    or not edge[0].startswith(lang) or edge[0] not in g or not distance(edge[1],2)):
                raise ValueError('invalid peer')


class Bridge:
    def __init__(self,graph):
        graph=json.loads(canonical(graph))
        validate(graph)
        self.identity=sha256(canonical(graph)).hexdigest()
        self.nodes=graph['nodes']
        self.anchors=tuple(graph['anchors'])
        self.revision=0
        self._lessons={}
        self.links={}
        for k,r in self.nodes.items():
            peers={}
            for v,margin in r['peers'].values():
                reverse,back=self.nodes[v]['peers'][k[:2]]
                if k==reverse:
                    peers[v]=min(margin,back)
            self.links[k]=peers

    def baseline(self,key):
        row=self.nodes[key]
        return row['raw'] if row['mutual'] else None

    def read(self,key):
        if key not in self.nodes:
            return dict(action='unknown',source=None,candidate=None)
        origin=key if key in self._lessons else next((p for p in self.links[key] if p in self._lessons),None)
        value=self._lessons[origin] if origin else self.baseline(key)
        return dict(action='review' if value else 'gap',source=origin,candidate=value)

    def priority(self,key):
        # Estimate where a single English lesson can change multiple results.
        # Only the unlabelled graph is visible to this policy.
        row=self.nodes[key]
        guide=self.baseline(key)
        total=0.
        for peer,margin in self.links[key].items():
            p=self.nodes[peer]
            proposal=self.baseline(peer)
            conflict=proposal!=guide
            alternate=p['learned']!=proposal
            weight=1+min(1,4*margin)
            total+=weight*(2*conflict+alternate+.5*(proposal is None)
                           +.25*(1-p['margin']))
        return total+.15*(row['learned']!=guide)

    def ask(self):
        candidates=[k for k in self.nodes if k.startswith('en') and k not in self._lessons and self.links[k]]
        return min(candidates,key=lambda k:(-self.priority(k),k),default=None)

    def _check(self,key,target):
        if (type(key) is not str or not key.startswith('en') or key not in self.nodes
                or (target is not None and target not in self.anchors)):
            raise ValueError('unknown source or target')

    def revise(self,key,target,revision,*,forget=False):
        if type(revision) is not int or revision!=self.revision or type(forget) is not bool:
            raise ValueError('stale or invalid revision')
        self._check(key,target)
        if forget:
            if key not in self._lessons or target is not None:
                raise ValueError('missing or conflicting retraction')
            del self._lessons[key]
        else:
            self._lessons[key]=target
        self.revision+=1

    def snapshot(self):
        state=dict(graph=self.identity,lessons=self._lessons,revision=self.revision)
        return canonical(dict(state=state,checksum=sha256(canonical(state)).hexdigest()))

    @classmethod
    def restore(cls,graph,data):
        obj=cls(graph)
        raw=json.loads(data,object_pairs_hook=unique)
        if type(raw) is not dict or set(raw)!={'state','checksum'}:
            raise ValueError('invalid snapshot')
        state=raw['state']
        if (type(state) is not dict or set(state)!={'graph','lessons','revision'}
                or raw['checksum']!=sha256(canonical(state)).hexdigest()
                or state['graph']!=obj.identity or type(state['revision']) is not int
                or type(state['lessons']) is not dict or state['revision']<len(state['lessons'])):
            raise ValueError('unmatched snapshot')
        for k,v in state['lessons'].items():
            obj._check(k,v)
        obj._lessons=state['lessons']
        obj.revision=state['revision']
        return obj

    def execute(self,command):
        if type(command) is not dict:
            raise ValueError('expected JSON object')
        op=command.get('op')
        if op=='read' and set(command)=={'op','key'} and type(command['key']) is str:
            result=self.read(command['key'])
        elif op=='ask' and set(command)=={'op'}:
            result=dict(question=self.ask())
        elif op in ('teach','forget') and set(command)==({'op','key','revision'}|
                                                          ({'target'} if op=='teach' else set())):
            self.revise(command['key'],command.get('target'),command['revision'],forget=op=='forget')
            result=self.read(command['key'])
        else:
            raise ValueError('invalid command')
        return dict(**result,revision=self.revision)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('table',type=Path)
    parser.add_argument('--anchors',default='60')
    parser.add_argument('--resume',type=Path)
    parser.add_argument('--save',type=Path)
    args=parser.parse_args()
    graph=json.loads(args.table.read_bytes(),object_pairs_hook=unique)['graphs'][args.anchors]
    reader=Bridge.restore(graph,args.resume.read_bytes()) if args.resume else Bridge(graph)
    if args.save and args.save.exists():
        parser.error('choose a new output file')
    for line in sys.stdin:
        try:
            result=reader.execute(json.loads(line,object_pairs_hook=unique))
        except (ValueError,TypeError,RecursionError):
            result=dict(error='invalid request or old revision',revision=reader.revision)
        print(json.dumps(result),flush=True)
    if args.save:
        import os
        fd=os.open(args.save,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,'wb') as out:
            out.write(reader.snapshot())


if __name__=='__main__':
    main()
