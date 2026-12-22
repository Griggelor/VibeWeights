"""Local read-only access to the course heads, with optional private training."""
import argparse
import json
from pathlib import Path
import tempfile
import numpy as np
from vibeweights.course11aj import Network, ARMS, SUBJECTS, train_course, schedule
from vibeweights.course11ai import pack
from vibeweights.action11ah import feature
from vibeweights.methods11aj import Composed, lesson
from vibeweights.school11ag import School
from methods11aj import GROUPS, GRAPH

CODES = (1,2,3,4,5,6,7,8,9,10,12)


class Head:
    def __init__(self, net, channel):
        self.net = net
        self.channel = channel

    def scores(self, x):
        return self.net.forward(self.channel,x)[1][:,:(5,11)[self.channel]]


class Reader:
    def __init__(self, snapshot, text_reader=lambda p:None, examples=None):
        net = Network.load(snapshot)
        self.school = School(text_reader)
        self.school.heads.update({k:Head(net,c) for c,k in enumerate(SUBJECTS)})
        self.rule = Composed().fit(lesson() if examples is None else examples)

    def apply(self, photo, motion, phrase):
        table = self.rule.interpret(phrase)
        if table is None or photo is None or motion is None:
            return None
        a,b = [int(self.school.query(k,x).argmax(1)[0]) for k,x in zip(SUBJECTS,(photo,motion))]
        pair = GROUPS['flower'][a],GROUPS['film'][b]
        branch = table[2*pair[0]+pair[1]]
        return dict(flower=a,film=CODES[b],groups=pair,branch=branch,path=GRAPH[branch])


def build(args):
    from course11aj import material
    with tempfile.TemporaryDirectory() as tmp:
        train,_,test,_,_ = material(Path(tmp),args.photos,args.weights,args.clips)
        net,stats = train_course(args.mode,args.seed,train,schedule(args.seed,train))
        snapshot = net.save()
        # Verify the reloaded reader on held-out examples before creating a file.
        learner = Reader(snapshot)
        hits = []
        for c,k in enumerate(SUBJECTS):
            x,y = test[k]
            scores = learner.school.query(k,x)
            if not np.array_equal(scores,net.forward(c,x)[1][:,:(5,11)[c]]):
                raise ValueError('reader drift')
            hits.append(int((scores.argmax(1)==y).sum()))
        with open(args.file,'xb') as f:
            f.write(snapshot)
        return dict(mode=args.mode,seed=args.seed,steps=stats['steps'],hits=hits)


def apply(args):
    import av
    from PIL import Image
    from photo11ag import encoder
    reader = Reader(Path(args.file).read_bytes())
    with Image.open(args.photo) as im:
        photo = pack(encoder(args.weights)([im.convert('RGB')]))
    frames = []
    with av.open(args.clip,metadata_errors='replace') as stream:
        for frame in stream.decode(video=0):
            frames.append(frame.reformat(width=64,height=48,format='gray').to_ndarray().copy())
            if len(frames)==24:
                break
    if len(frames)<24:
        raise ValueError('need 24 frames')
    motion = pack(feature(np.stack(frames[4:24]))[0][None])
    return reader.apply(photo,motion,args.phrase)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='operation',required=True)
    teach = sub.add_parser('teach')
    for item in ('file','photos','weights','clips'):
        teach.add_argument(item)
    teach.add_argument('--mode',choices=ARMS,default='grow')
    teach.add_argument('--seed',type=int,default=16521)
    choose = sub.add_parser('apply')
    for item in ('file','weights','photo','clip','phrase'):
        choose.add_argument(item)
    args = parser.parse_args()
    print('PT11AJ READER '+json.dumps(build(args) if args.operation=='teach' else apply(args)))
