"""Synthetic tariffs only. No transport, raw text, device identifiers or credentials."""
from dataclasses import dataclass, field
import json
from .access11bc import display
from .questions11bc import Frame, decide

MODES = ('local', 'full', 'targeted', 'notes', 'weights')


def band(x):
    if type(x) is not int or not 0 <= x < 8:
        raise ValueError('Tarif außerhalb der Simulation.')
    return x


def request(index):
    """Only public identifiers cross the simulated subject boundary."""
    return dict(op='threshold', tariff=band(index))


@dataclass
class Profile:
    style: str
    revision: int = 0

    def change(self, value):
        if value not in ('plain', 'json'):
            raise ValueError('Format')
        self.style = value
        self.revision += 1


@dataclass
class Tuition:
    """A two-point fit. The chosen family and the meaning of its input are supplied."""
    coeff: tuple = ()
    examples: dict = field(default_factory=dict)

    def update(self, x, y):
        if type(y) is not int or not 0 <= y <= 100:
            raise ValueError('Invalid lesson')
        self.examples[band(x)] = y
        if len(self.examples) == 2:
            (a, u), (b, v) = self.examples.items()
            slope = (v - u) / (b - a)
            self.coeff = (u - slope * a, slope)
            self.examples.clear()

    def predict(self, x):
        x = band(x)
        if not self.coeff:
            return self.examples.get(x)
        a, b = self.coeff
        y = a + b * x
        return int(y) if 0 <= y <= 100 and float(y).is_integer() else None


class Local:
    def __init__(self, mode, reader, weights):
        if mode not in MODES:
            raise ValueError('Unknown mode')
        self.mode, self.reader, self.weights = mode, reader, weights
        self.profiles = {}
        self.notes = {}
        self.tuition = Tuition()

    def snapshot(self):
        return json.dumps(dict(profiles={k: vars(v) for k, v in self.profiles.items()},
                               mode=self.mode, notes=self.notes, coeff=self.tuition.coeff,
                               examples=self.tuition.examples), allow_nan=False, sort_keys=True)

    @classmethod
    def restore(cls, payload, reader, weights):
        state = json.loads(payload)
        obj = cls(state['mode'], reader, weights)
        obj.profiles = {k: Profile(**v) for k, v in state['profiles'].items()}
        obj.notes = {int(k): v for k, v in state['notes'].items()}
        obj.tuition = Tuition(tuple(state['coeff']), {int(k): v for k, v in state['examples'].items()})
        return obj

    def solve(self, profile, index, basket, fee, teacher, valid, *, public_fixture=False):
        band(index)
        state = Frame('versand', dict(warenwert=basket, porto=fee))
        style = self.profiles[profile].style

        def result(value, origin):
            return dict(value=value, rendered=display(value, style), origin=origin)

        action = decide(state, self.reader, self.weights)
        if action['kind'] == 'result':
            return result(action['value'], 'local')
        if action.get('field') != 'freigrenze' or action.get('to') != 'fachregel':
            return None
        if self.mode == 'local':
            return None
        if self.mode == 'full':
            if public_fixture is not True:
                return None
            try:
                price = teacher(dict(op='quote', tariff=index, basket=basket, fee=fee))
            except (TimeoutError, PermissionError):
                return None
            if type(price) is not int or price not in (0, fee):
                return None
            return result(price, 'delegation')
        cutoff = self.notes.get(index) if self.mode == 'notes' else self.tuition.predict(index)
        origin = 'notes' if self.mode == 'notes' else 'weights'
        if cutoff is None:
            try:
                cutoff = teacher(request(index))
            except (TimeoutError, PermissionError):
                return None
            origin = 'teacher'
        if type(cutoff) is not int or not 1 <= cutoff <= 100 or valid(index, cutoff) is not True:
            return None
        if origin == 'teacher':
            if self.mode == 'notes':
                self.notes[index] = cutoff
            if self.mode == 'weights':
                self.tuition.update(index, cutoff)
        resolved = decide(state.updated('freigrenze', cutoff), self.reader, self.weights)
        return result(resolved['value'], origin)
