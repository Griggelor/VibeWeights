"""A private inquiry ledger. The trusted external host holds the expected receipts."""
from copy import deepcopy
import json
from random import Random

from .inquiry11p import propose
from .school10 import digest, encode, require


class Journal:
    def __init__(self, worlds, identity, lessons):
        self.worlds = worlds
        self.identity = identity
        self.initial = [ep for ep, _ in lessons]
        self.events = []
        self.scores = worlds.start[:]
        self.pending = None

    def save(self):
        require(self.pending is None, 'incomplete question')
        data = dict(identity=self.identity, scores=self.scores, events=self.events)
        return encode(data), digest(data)

    @classmethod
    def restore(cls, worlds, identity, lessons, payload, expected):
        data = json.loads(payload)
        require(digest(data) == expected and identity == data['identity'], 'untrusted checkpoint')
        obj = cls(worlds, identity, lessons)
        for event in data['events']:
            obj.pending = event['proposal']
            obj.commit(event['reply'], event['approval'])
        require(obj.save() == (payload, expected), 'inconsistent ledger')
        return obj

    def ask(self, seed, index, mode, offers):
        require(self.pending is None and (not self.events or
                index > self.events[-1]['proposal']['index']), 'invalid question order')
        before = self.save()[1]
        examples = self.initial + [e['proposal']['ep'] for e in self.events if e['reply'] is not None]
        rng = Random(f'voters/{seed}/{index}')
        voters = self.worlds.voters(self.scores, rng)
        strategy = 'invent' if mode in ('selective', 'small') else mode
        ep, stats = propose(f'ask/{seed}/{index}', examples, voters,
                            4 if mode == 'small' else 16, strategy, offers)
        stats['unused'] = stats['inspected']-1
        stats['novel'] = digest(ep) not in {digest(x) for x in examples}
        request = mode != 'selective' or stats['disagreement'] > 0
        self.pending = dict(before=before, index=index, ep=ep, stats=stats, request=request)
        return deepcopy(self.pending)

    def commit(self, reply, approved):
        question = self.pending
        require(question is not None, 'no open question')
        self.pending = None
        try:
            require(question['before'] == self.save()[1], 'stale proposal')
            require(approved == digest([question, reply]), 'unbound teacher confirmation')
            require(question['request'] == (reply is not None), 'wrong teacher budget')
            if reply is not None:
                require(len(reply) == 2 and all(type(y) is int and y in (0, 1) for y in reply),
                        'invalid teacher reply')
                scores = self.scores[:]
                self.worlds.update(scores, question['ep'], tuple(reply))
                self.scores = scores
        except Exception:
            self.pending = question
            raise
        self.events.append(dict(proposal=question, reply=deepcopy(reply), approval=approved))
