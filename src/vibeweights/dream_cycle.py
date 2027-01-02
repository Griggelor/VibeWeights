"""One private wake/sleep session plus a reversible history of learned concepts."""
from dataclasses import dataclass
from functools import lru_cache
import json
from random import Random

from . import growth12 as g, sprout12 as z
from .dream_read import predict
from .dream_search import START, check, evolve, sleep


@lru_cache(maxsize=256)
def _local(pool,rows):
    """Same local Growth as N62, replaying only the billed observations."""
    model = z.Growth(pool[:24],pool[24:],[],(0,)*16)
    model._events = [(pool.index(x),y,1) for x,y in rows]
    head = model.contest().head
    return sum(g.infer(head,f'{i:06b}')<<i for i in range(64))


def _loss(mask,rows):
    return sum(predict(mask,x)!=y for x,y in rows)


@dataclass(frozen=True)
class Concept:
    mask: int
    local: int
    candidate: int
    awake: int
    adopted: bool
    checks: tuple
    conflicts: tuple
    sources: tuple
    program: tuple
    revised: bool = False


class Lesson:
    """Sequential issue/reply. The 16th observation triggers sleep without a judge."""
    def __init__(self,pool,memories,seed,population=START):
        check(population)
        if type(seed) is not int or seed<0 or len(pool)!=32:
            raise ValueError('invalid session')
        g._points(pool)
        self.pool = tuple(pool)
        self.seed = seed
        self.population = population
        self._memory = dict(memories)
        for key,m in self._memory.items():
            if type(key) is not str or not key:
                raise ValueError('invalid source')
            predict(m,'000000')
        order = sorted(pool)
        Random(seed).shuffle(order)
        self._first,self._checks = tuple(order[4:20]),tuple(order[:4])
        self._rows = []
        self._pending = None
        self._dream = None
        self._awake = None
        self._result = None

    @property
    def rows(self):
        return tuple(self._rows)

    @property
    def dream(self):
        return self._dream

    def issue(self):
        if self._pending is not None:
            raise ValueError('pending reply')
        if len(self._rows)==24:
            return None
        plan = self._first
        if self._dream is not None:
            plan += self._dream.questions + self._checks
        self._pending = plan[len(self._rows)]
        return self._pending

    def reply(self,x,y):
        if self._pending is None or x!=self._pending or type(y) is not int or y not in (0,1):
            raise ValueError('invalid or unrequested reply')
        rows = self.rows+((x,y),)
        if len(rows)==16:
            awake = _local(self.pool,rows)
            available = set(self.pool).difference(self._first,self._checks)
            night = sleep(self.population,self._memory,rows,available,awake,self.seed)
            self._awake,self._dream = awake,night
        if len(rows)==24:
            # Exactly one nominee fixed at sleep. Do not select among many guesses
            # by searching the four controls. An exact tie stays with local growth.
            _,_,slot,nominee,ids = self._dream.best
            checks = tuple(_loss(m,rows[20:]) for m in (self._awake,nominee))
            conflicts = tuple(_loss(m,rows[16:20]) for m in (self._awake,nominee))
            accept = (checks[1]<checks[0] and conflicts[1]<=conflicts[0]
                      and _loss(nominee,rows)<=_loss(self._awake,rows))
            local = _local(self.pool,rows)
            self._result = Concept(nominee if accept else local,local,nominee,
                self._awake,accept,checks,conflicts,ids,self.population[slot])
        self._rows.append((x,y))
        self._pending = None

    def result(self):
        if self._result is None:
            raise ValueError('incomplete lesson')
        return self._result


def _validate_key(name):
    if type(name) is not str or not name.strip():
        raise ValueError('invalid name')


class World:
    """Private concepts only. No path to the project's protected factual core.

    Persist real observations instead of trusting stored conclusions. A revision
    conservatively retracts dependent dreams and credit while keeping all bills.
    """
    def __init__(self,memories,seed=6401,mode='learn'):
        if type(seed) is not int or seed<0 or mode not in ('learn','fixed','random'):
            raise ValueError('invalid world')
        self._initial = dict(memories)
        for key,mask in self._initial.items():
            _validate_key(key)
            predict(mask,'000000')
        self._seed,self._mode = seed,mode
        self._programs = START
        self._scores = {}
        self._operations = []
        self._concepts = {}
        self._lessons = {}
        self._before = {}
        self._revision = {}

    @property
    def programs(self):
        return self._programs

    @property
    def memories(self):
        return {**self._initial,**{k:v.mask for k,v in self._concepts.items()}}

    def concept(self,key):
        return self._concepts[key]

    def _begin(self,key,pool):
        _validate_key(key)
        if key in self.memories:
            raise ValueError('duplicate concept')
        return Lesson(pool,self.memories,self._seed+len(self._lessons),self._programs)

    def _finish(self,key,session):
        result = session.result()
        pop,credit = evolve(session.dream,session.rows[16:],self._scores,
                            session.seed,self._mode)
        self._before[key] = self._programs,self._scores
        self._programs,self._scores = pop,credit
        self._lessons[key] = session.pool,session.rows
        self._revision[key] = 1
        self._concepts[key] = result
        self._operations.append(('lesson',key,session.pool,session.rows))
        return result

    def study(self,key,pool,answer):
        """One external reply per requested point. Failed sessions never publish."""
        session = self._begin(key,pool)
        version = len(self._operations)
        while (x:=session.issue()) is not None:
            session.reply(x,answer(x))
        if version!=len(self._operations):
            raise ValueError('stale lesson')
        return self._finish(key,session)

    def correct(self,key,x,y,*,revision):
        if key not in self._lessons or type(revision) is not int or revision!=self._revision[key]+1:
            raise ValueError('stale revision')
        pool,rows = self._lessons[key]
        if x not in dict(rows) or dict(rows)[x]==y or type(y) is not int or y not in (0,1):
            raise ValueError('unknown or unchanged observation')
        changed = tuple((k,y if k==x else v) for k,v in rows)
        # Re-evaluating the new policy on old probes would silently credit
        # counterfactual forecasts. Retract the suffix and use local replay.
        keys = list(self._lessons)
        suffix = keys[keys.index(key):]
        replacements = {}
        for name in suffix:
            points,samples = self._lessons[name]
            m = _local(points,changed if name==key else samples)
            replacements[name] = Concept(m,m,m,m,False,(),(),(),(),True)
        self._lessons[key] = pool,changed
        self._concepts.update(replacements)
        self._programs,self._scores = self._before[key]
        for name in suffix:
            self._before[name] = self._programs,self._scores
        self._revision[key] = revision
        self._operations.append(('correct',key,x,y,revision))
        return tuple(suffix)

    def dump(self):
        body = dict(version=1,initial=self._initial,seed=self._seed,mode=self._mode,
                    operations=self._operations,programs=self._programs,
                    derived=g.digest([self.memories,sorted(self._scores.items())]))
        return g.encode(dict(body=body,checksum=g.digest(body)))

    @classmethod
    def load(cls,raw):
        try:
            data = json.loads(raw)
            body = data['body']
            if g.digest(body)!=data['checksum']:
                raise ValueError('changed journal')
            obj = cls(body['initial'],body['seed'],body['mode'])
            for action,key,*args in body['operations']:
                if action=='lesson':
                    pool,rows = args
                    lesson = obj._begin(key,pool)
                    for x,y in rows:
                        if lesson.issue()!=x:
                            raise ValueError('changed question sequence')
                        lesson.reply(x,y)
                    obj._finish(key,lesson)
                elif action=='correct':
                    x,y,rev = args
                    obj.correct(key,x,y,revision=rev)
                else:
                    raise ValueError('invalid journal entry')
            if obj.dump()!=raw:
                raise ValueError('changed learning contract')
            return obj
        except (KeyError,TypeError,IndexError) as err:
            raise ValueError('malformed journal') from err
