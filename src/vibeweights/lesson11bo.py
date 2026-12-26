"""Local teaching session with a fixed, transferable advisory plan. No network."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

if __package__:
    from .bridge11bn import canonical, unique
    from .sources11bo import SourceBook
    from .context11bo import Adviser, Filter
    from .strategy11bo import Rule, History, Planner
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from bridge11bn import canonical, unique
    from sources11bo import SourceBook
    from context11bo import Adviser, Filter
    from strategy11bo import Rule, History, Planner


class Session:
    """The budget limits purchases. Retractions never restore spent credits."""
    def __init__(self, graph, rule, history, budget=12, *, model=None):
        self.adviser = Adviser(graph, rule, model) if model is not None else None
        self.plan = dict((self.adviser or Planner(graph, rule)).plan(history, budget))
        self.config = dict(rule=sha256(rule.encode()).hexdigest(), history=vars(history).copy(),
                           budget=budget, plan=self.plan)
        if model is not None:
            self.config['filter'] = sha256(model.encode()).hexdigest()
        self.book = SourceBook(graph)
        self.spent = 0

    def execute(self, command):
        if type(command) is not dict:
            raise ValueError('object required')
        op = command.get('op')
        fields = set(command)
        key = command.get('key')
        if op == 'plan' and fields == {'op'}:
            tasks = []
            for word, q in self.plan.items():
                current = self.book.status(word)
                todo = [s for s in 'AB'[:q] if s not in current['sources']]
                if todo:
                    tasks.append(dict(key=word, quorum=q, missing=todo))
            result = dict(remaining=self.config['budget']-self.spent, tasks=tasks)
        elif op in ('read', 'status') and fields == {'op', 'key'}:
            if op == 'status':
                result = self.book.status(key)
            elif self.adviser is None:
                result = self.book.read(key)
            else:
                result = self.adviser.read(self.book, key)
        elif (op in ('teach', 'forget') and
              fields == {'op', 'key', 'source', 'revision'} | ({'target'} if op == 'teach' else set())):
            if type(key) is not str or key not in self.plan:
                raise ValueError('unplanned key')
            source = command['source']
            if source not in tuple('AB'[:self.plan[key]]):
                raise ValueError('unplanned source')
            if op == 'teach':
                if self.spent >= self.config['budget']:
                    raise ValueError('budget exhausted')
                self.book.teach(key, source, command['target'], command['revision'], quorum=self.plan[key])
                self.spent += 1
            else:
                self.book.forget(key, source, command['revision'])
            result = self.book.status(key)
        else:
            raise ValueError('invalid command')
        return dict(**result, revision=self.book.revision, spent=self.spent)

    def dump(self):
        state = dict(config=self.config, book=json.loads(self.book.snapshot()), spent=self.spent)
        return canonical(dict(state=state, checksum=sha256(canonical(state)).hexdigest()))

    @classmethod
    def restore(cls, graph, rule, data, *, model=None):
        try:
            state = json.loads(data, object_pairs_hook=unique)['state']
            config = state['config']
            session = cls(graph, rule, History(**config['history']), config['budget'], model=model)
            book = SourceBook.restore(graph, canonical(state['book']))
            session.book = book
            session.spent = state['spent']
            active = 0
            for key, (quorum, reports) in state['book']['state']['entries'].items():
                if session.plan.get(key) != quorum or not set(reports) <= set('AB'[:quorum]):
                    raise ValueError('unplanned evidence')
                active += len(reports)
            # Every withdrawal consumed a prior purchase. Replacements also cost one.
            if (type(session.spent) is not int or
                    not active <= session.spent <= min(book.revision, config['budget']) or
                    book.revision-session.spent > session.spent-active or
                    session.dump() != data):
                raise ValueError('inconsistent session')
        except (KeyError, TypeError, RecursionError, OverflowError) as exc:
            raise ValueError('invalid session') from exc
        return session


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('table', type=Path)
    parser.add_argument('rule', type=Path)
    parser.add_argument('--anchors', default='75')
    start = parser.add_mutually_exclusive_group(required=True)
    start.add_argument('--history', nargs=4, type=int, metavar=('PAIRS','A_OK','BOTH_OK','SAME_WRONG'))
    start.add_argument('--resume', type=Path)
    parser.add_argument('--save', type=Path)
    parser.add_argument('--filter', type=Path)
    args = parser.parse_args()
    if args.save and args.save.exists():
        parser.error('choose a new snapshot file')
    try:
        table = json.loads(args.table.read_bytes(), object_pairs_hook=unique)
        graph = table['graphs'][args.anchors]
        raw = args.rule.read_bytes()
        rule = Rule.load(raw) if raw.startswith(b'VWR1') else Rule.from_report(raw)
        model = Filter.load(args.filter.read_bytes().rstrip()) if args.filter else None
        s = (Session.restore(graph, rule, args.resume.read_bytes(), model=model) if args.resume
             else Session(graph, rule, History(*args.history), model=model))
    except (ValueError, KeyError, TypeError, RecursionError, OverflowError, OSError):
        parser.error('cannot load table, rule, history or matching session')
    for line in sys.stdin:
        try:
            reply = s.execute(json.loads(line, object_pairs_hook=unique))
        except (ValueError, TypeError, RecursionError):
            reply = dict(error='invalid request, budget or revision',
                         revision=s.book.revision, spent=s.spent)
        print(json.dumps(reply), flush=True)
    if args.save:
        # A failed write must never leave a truncated snapshot at the target.
        with TemporaryDirectory(dir=args.save.parent) as tmp:
            path = Path(tmp)/'session'
            fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, 'wb') as out:
                out.write(s.dump())
            os.link(path, args.save)


if __name__ == '__main__':
    main()
