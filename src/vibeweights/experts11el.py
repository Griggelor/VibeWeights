"""Optional dispatch to materialized EH specializations. No writes during inference."""
from dataclasses import dataclass, field, replace
from hashlib import sha256
import json

from .alias11ef import AliasHead, slots
from .tensor11cn import parse_json
from .world11eh import School


@dataclass(frozen=True, slots=True)
class Result:
    world: str | None
    expert: str | None
    answer: str | tuple | None
    reason: str

    @property
    def calls(self):
        return int(self.expert is not None)


@dataclass(frozen=True, slots=True)
class Council:
    school: School
    # Slot -> owner. Nonidentity wiring exists only for deliberate ablations.
    wiring: tuple = ()
    heads: tuple = field(init=False, repr=False)

    def __post_init__(self):
        if type(self.school) is not School or type(self.wiring) is not tuple:
            raise ValueError('invalid council')
        if any(type(pair) is not tuple or len(pair) != 2 or
               any(type(w) is not str or w not in self.school.router.labels for w in pair)
               for pair in self.wiring):
            raise ValueError('invalid assignment')
        active = tuple(w for w, _ in self.wiring)
        if active != tuple(sorted(set(active))) or active != tuple(sorted(h for _, h in self.wiring)):
            raise ValueError('heads must form a permutation of active slots')
        object.__setattr__(self, 'heads', tuple((h, self.school.matrix(h)) for h in active))

    @classmethod
    def from_school(cls, school):
        if type(school) is not School:
            raise ValueError('expected school')
        return cls(school, tuple((w, w) for w in school.router.labels))

    def install(self, world):
        if type(world) is not str or world in dict(self.wiring):
            raise ValueError('expected inactive world')
        return replace(self, wiring=tuple(sorted(self.wiring+((world, world),))))

    def remove(self, world):
        mapping = dict(self.wiring)
        if type(world) is not str or mapping.get(world) != world:
            raise ValueError('expected installed, correctly wired world')
        del mapping[world]
        return replace(self, wiring=tuple(mapping.items()))

    def swap_for_control(self, left, right):
        mapping = dict(self.wiring)
        if (type(left) is not str or type(right) is not str or left == right
                or left not in mapping or right not in mapping):
            raise ValueError('expected two active slots')
        mapping[left], mapping[right] = mapping[right], mapping[left]
        return replace(self, wiring=tuple(mapping.items()))

    def record(self, scope, world, source, cue, revision, term):
        return replace(self, school=self.school.record(scope, world, source, cue, revision, term))

    def _select(self, scope, context, minimum):
        if type(scope) is not str or scope != self.school.scope:
            raise ValueError('wrong scope')
        world, reason = self.school.router.route(context, minimum)
        owner = dict(self.wiring).get(world)
        if world and not owner:
            reason = 'absent'
        return world, owner, reason

    def ask(self, scope, context, cue, x, y, minimum=2):
        if not all(type(w) is str for w in (cue, x, y)):
            raise ValueError('expected lexical query')
        world, owner, reason = self._select(scope, context, minimum)
        if owner is None:
            return Result(world, None, None, reason)
        answer = dict(self.heads)[owner].choose(cue, x, y)
        return Result(world, owner, answer, 'alias' if answer else 'unresolved')

    def infer(self, parent, scope, context, frame, minimum=2):
        world, owner, reason = self._select(scope, context, minimum)
        if frame.blocked:
            return Result(world, None, None, 'operator')
        reserved = {w for a, b, _ in parent.expert.parent.families for w in (a, b)}
        if reserved.intersection(self.school.terms+self.school.cues):
            raise ValueError('reserved role marker')
        words = frame.tokens
        q = slots(words)
        # Ordinary reports retain their original path even with no specialization.
        if (q is None or words[q] in (words[4], words[9]) or
                reserved.intersection(words)):
            answer, path = parent.infer(frame)
            return Result(world, None, answer, path)
        if owner is None:
            return Result(world, None, None, reason)
        answer, path = AliasHead(parent, dict(self.heads)[owner]).infer(frame)
        return Result(world, owner, answer, path)

    def pack(self):
        if any(w != h for w, h in self.wiring):
            raise ValueError('cannot persist experimental miswiring')
        obj = dict(schema='vw-el-1', active=[w for w, _ in self.wiring],
                   school=parse_json(self.school.pack()))
        raw = json.dumps(obj, sort_keys=True, separators=(',', ':')).encode()
        if len(raw) > 40 << 20:
            raise ValueError('council exceeds snapshot limit')
        return raw

    @classmethod
    def unpack(cls, raw, digest):
        if (type(raw) is not bytes or len(raw) > 40 << 20 or type(digest) is not str
                or sha256(raw).hexdigest() != digest):
            raise ValueError('unverified council')
        obj = parse_json(raw)
        if type(obj) is not dict:
            raise ValueError('invalid council')
        s = obj.get('school')
        if type(s) is not dict or type(obj.get('active')) is not list:
            raise ValueError('invalid council manifest')

        payload = json.dumps(s, sort_keys=True, separators=(',', ':')).encode()
        school = School.unpack(payload, sha256(payload).hexdigest())
        council = cls(school, tuple((w, w) for w in obj['active']))
        if council.pack() != raw:
            raise ValueError('noncanonical council')
        return council
