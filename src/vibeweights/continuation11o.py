"""Private continuation of a sealed PT11N stand. No access to exam generators."""
from copy import deepcopy
import json
from time import perf_counter

from .continuation11n import Pupil
from .routes11o import Routes, fixed, neural_inputs, raw, read
from .school10 import digest, encode, require
from .sequence11n import Dynamics

MODES = ('open', 'neural', 'fixed', 'flat', 'cut', 'position')


class Course:
    def __init__(self, parent, identity):
        self.identity = identity
        self.origin = parent.save()[1]
        self.pupil = deepcopy(parent)
        self.open = Routes()
        self.flat = Routes(flat=True)
        self.fixed = Dynamics()
        self.journal = []
        self._seal = digest([identity, self.origin, parent.projection, parent.facts])

    def save(self):
        require(digest([self.identity, self.origin, self.pupil.projection,
                        self.pupil.facts]) == self._seal, 'changed protected input')
        child, receipt = self.pupil.save()
        data = dict(version='pt11o-v1', identity=self.identity, origin=self.origin,
                    child=child, receipt=receipt, journal=self.journal,
                    open=self.open.state(), flat=self.flat.state(), fixed=self.fixed.state())
        return encode(data), digest(data)

    @classmethod
    def restore(cls, ancestor, parent, identity, payload, expected):
        data = json.loads(payload)
        obj = cls(parent, identity)
        require(digest(data) == expected and obj.origin == data['origin'] and
                identity == data['identity'], 'untrusted checkpoint')
        obj.pupil = Pupil.restore(ancestor, parent.identity, parent.arm,
                                  data['child'], data['receipt'])
        obj.open = Routes.restore(data['open'])
        obj.flat = Routes.restore(data['flat'])
        for key in vars(obj.fixed):
            setattr(obj.fixed, key, data['fixed'][key])
        obj.journal = data['journal']
        require(obj.save() == (payload, expected), 'changed course after restart')
        return obj

    def advance(self, rows, *, omit=None):
        require(omit is None or 0 <= omit < len(rows), 'invalid withdrawal')
        accepted = [row for i, row in enumerate(rows) if i != omit]
        records = []
        for text, y, b in accepted:
            episode = read(text, self.pupil.meanings)
            require(episode and type(y) is int and type(b) is int and y in (0, 1)
                    and b in (0, 1), 'invalid example')
            records.append((episode, (y, b)))
        times = dict(open=0., flat=0., fixed=0., neural=0.)
        first = not self.journal
        if first:
            require(len(records) >= 64 and all(len(e[1]) == 1 for e, _ in records[:64]),
                    'need single observations')
            examples = [(raw(e), *labels) for e, labels in records[:64]]
            for key, route in [('open', self.open), ('flat', self.flat)]:
                t = perf_counter()
                route.model.fit(examples, flat=route.flat)
                times[key] += perf_counter()-t
        for index, (episode, labels) in enumerate(records):
            t = perf_counter()
            inputs = neural_inputs(self.pupil, episode)
            predictions = [h.predict(x) for h, x in zip(self.pupil.heads, inputs)]
            for h, m, x, p, y in zip(self.pupil.heads, self.pupil.methods, inputs,
                                      predictions, labels, strict=True):
                m.observe(x, y, p)
                h.learn(x, y)
            self.pupil.used += 1
            times['neural'] += perf_counter()-t
            if len(episode[1]) == 1:
                t = perf_counter()
                source, gate, old, sign, size, goal = raw(episode)
                self.fixed.observe((source, [(gate, sign, size, old)], goal), labels,
                                   tuple(int(p >= .5) for p in predictions))
                times['fixed'] += perf_counter()-t
            if not first or index >= 64:
                for key, route in [('open', self.open), ('flat', self.flat)]:
                    t = perf_counter()
                    route.observe(episode, labels)
                    times[key] += perf_counter()-t
        self.journal.append(dict(events=digest(accepted), used=len(accepted), omit=omit))
        return times

    def answers(self, text):
        episode = read(text, self.pupil.meanings)
        if episode is None:
            return None
        inputs = neural_inputs(self.pupil, episode)
        direct = tuple(int(h.predict(x) >= .5) for h, x in zip(self.pupil.heads, inputs))
        supplied = fixed(self.fixed, episode)
        guesses = dict(open=self.open.predict(episode), neural=direct, fixed=supplied or direct,
                       flat=self.flat.predict(episode), cut=self.open.predict(episode, cut=True),
                       position=self.open.predict(read(text, self.pupil.meanings, positional=True)))
        return guesses, supplied is not None
